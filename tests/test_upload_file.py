"""Тесты для BaseConnection.upload_file."""

from unittest.mock import AsyncMock, Mock, patch

import puremagic
import pytest
from aiohttp import ClientSession
from maxapi.client.default import DefaultConnectionProperties
from maxapi.connection.base import BaseConnection
from maxapi.enums.upload_type import UploadType
from maxapi.types.input_media import InputMedia, InputMediaBuffer


def _make_connection_with_bot(*, session=None):
    """Создаёт BaseConnection с замоканным ботом."""
    conn = BaseConnection()
    bot = Mock()
    bot.default_connection = DefaultConnectionProperties()
    bot.session = session
    conn.bot = bot
    return conn, bot


class TestUploadFileMimetypesFallback:
    """Тесты для mimetypes.guess_type() фоллбэка в upload_file."""

    @pytest.mark.asyncio
    async def test_known_extension_uses_guessed_mime(self, tmp_path):
        """Для .png используется результат guess_type."""
        test_file = tmp_path / "photo.png"
        test_file.write_bytes(b"fake-png-data")

        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value='{"token":"t"}')

        mock_cm = AsyncMock()
        mock_cm.__aenter__.return_value = mock_response
        mock_cm.__aexit__.return_value = False

        mock_session = AsyncMock(spec=ClientSession)
        mock_session.closed = False
        mock_session.post = Mock(return_value=mock_cm)

        conn, _bot = _make_connection_with_bot(session=mock_session)

        await conn.upload_file(
            url="https://upload.example.com",
            path=str(test_file),
            type=UploadType.IMAGE,
        )

        mock_session.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_unknown_extension_falls_back_to_type_wildcard(
        self, tmp_path
    ):
        """Для неизвестного расширения используется фоллбэк type/*."""
        test_file = tmp_path / "data.xyz123unknownext"
        test_file.write_bytes(b"some-data")

        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value='{"token":"t"}')

        mock_cm = AsyncMock()
        mock_cm.__aenter__.return_value = mock_response
        mock_cm.__aexit__.return_value = False

        mock_session = AsyncMock(spec=ClientSession)
        mock_session.closed = False
        mock_session.post = Mock(return_value=mock_cm)

        conn, _bot = _make_connection_with_bot(session=mock_session)

        with patch(
            "maxapi.connection.base.mimetypes.guess_type",
            return_value=(None, None),
        ):
            await conn.upload_file(
                url="https://upload.example.com",
                path=str(test_file),
                type=UploadType.FILE,
            )

        mock_session.post.assert_called_once()


class TestUploadFileTempSession:
    """Тесты для fallback ClientSession с timeout в upload_file."""

    @pytest.mark.asyncio
    async def test_temp_session_with_timeout_when_no_session(self, tmp_path):
        """Если bot.session is None, создаётся временная сессия с timeout."""
        test_file = tmp_path / "doc.pdf"
        test_file.write_bytes(b"fake-pdf")

        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value='{"token":"t"}')

        conn, bot = _make_connection_with_bot(session=None)
        expected_timeout = bot.default_connection.timeout

        mock_cm = AsyncMock()
        mock_cm.__aenter__.return_value = mock_response
        mock_cm.__aexit__.return_value = False

        mock_temp_session = AsyncMock()
        mock_temp_session.post = Mock(return_value=mock_cm)

        with patch(
            "maxapi.connection.base.ClientSession",
        ) as mock_cs_cls:
            mock_cs_cls.return_value.__aenter__ = AsyncMock(
                return_value=mock_temp_session
            )
            mock_cs_cls.return_value.__aexit__ = AsyncMock(return_value=False)
            await conn.upload_file(
                url="https://upload.example.com",
                path=str(test_file),
                type=UploadType.FILE,
            )

            mock_cs_cls.assert_called_once()
            kwargs = mock_cs_cls.call_args.kwargs
            assert kwargs["timeout"] is expected_timeout
            assert "connector" in kwargs
            mock_temp_session.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_temp_session_with_timeout_when_session_closed(
        self, tmp_path
    ):
        """Если bot.session.closed=True, создаётся временная сессия."""
        test_file = tmp_path / "doc.txt"
        test_file.write_bytes(b"data")

        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value='{"token":"t"}')

        closed_session = Mock(spec=ClientSession)
        closed_session.closed = True

        conn, bot = _make_connection_with_bot(session=closed_session)
        expected_timeout = bot.default_connection.timeout

        mock_cm = AsyncMock()
        mock_cm.__aenter__.return_value = mock_response
        mock_cm.__aexit__.return_value = False

        mock_temp_session = AsyncMock()
        mock_temp_session.post = Mock(return_value=mock_cm)

        with patch(
            "maxapi.connection.base.ClientSession",
        ) as mock_cs_cls:
            mock_cs_cls.return_value.__aenter__ = AsyncMock(
                return_value=mock_temp_session
            )
            mock_cs_cls.return_value.__aexit__ = AsyncMock(return_value=False)
            await conn.upload_file(
                url="https://upload.example.com",
                path=str(test_file),
                type=UploadType.FILE,
            )

            mock_cs_cls.assert_called_once()
            kwargs = mock_cs_cls.call_args.kwargs
            assert kwargs["timeout"] is expected_timeout
            assert "connector" in kwargs

    @pytest.mark.asyncio
    async def test_uses_existing_session_when_open(self, tmp_path):
        """Если bot.session открыта, используется она, а не temp."""
        test_file = tmp_path / "img.jpg"
        test_file.write_bytes(b"jpeg-data")

        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value='{"token":"t"}')

        mock_cm = AsyncMock()
        mock_cm.__aenter__.return_value = mock_response
        mock_cm.__aexit__.return_value = False

        mock_session = AsyncMock(spec=ClientSession)
        mock_session.closed = False
        mock_session.post = Mock(return_value=mock_cm)

        conn, _bot = _make_connection_with_bot(session=mock_session)

        with patch(
            "maxapi.connection.base.ClientSession",
        ) as mock_cs_cls:
            await conn.upload_file(
                url="https://upload.example.com",
                path=str(test_file),
                type=UploadType.IMAGE,
            )

            mock_cs_cls.assert_not_called()
            mock_session.post.assert_called_once()


class TestUploadFileBufferPuremagicFallback:
    """Тесты фоллбэка mime-типа в upload_file_buffer."""

    @pytest.mark.parametrize(
        (
            "filename",
            "guessed_type",
            "buffer",
            "expected_filename",
            "expected_mime",
        ),
        [
            pytest.param(
                "report.csv",
                ("text/csv", None),
                b"%PDF-1.7",
                "report.csv",
                "text/csv",
                id="known-mime",
            ),
            pytest.param(
                "Отчёт.xlsx",
                (None, None),
                b"PK\x03\x04",
                "Отчёт.xlsx",
                (
                    "application/vnd.openxmlformats-officedocument."
                    "spreadsheetml.sheet"
                ),
                id="xlsx-without-system-mime",
            ),
            pytest.param(
                "slides.pptx",
                (None, None),
                b"PK\x03\x04",
                "slides.pptx",
                (
                    "application/vnd.openxmlformats-officedocument."
                    "presentationml.presentation"
                ),
                id="pptx-without-system-mime",
            ),
            pytest.param(
                "photo.bin",
                ("application/octet-stream", None),
                b"\x89PNG\r\n\x1a\n",
                "photo.bin",
                "image/png",
                id="generic-mime",
            ),
            pytest.param(
                "archive.tar.gz",
                ("application/x-tar", "gzip"),
                b"\x1f\x8b\x08",
                "archive.tar.gz",
                "application/x-gzip",
                id="compressed-file",
            ),
            pytest.param(
                "document.unknownext",
                (None, None),
                b"%PDF-1.7",
                "document.unknownext",
                "application/pdf",
                id="unknown-extension",
            ),
            pytest.param(
                "document",
                (None, None),
                b"%PDF-1.7",
                "document.pdf",
                "application/pdf",
                id="no-extension",
            ),
        ],
    )
    async def test_filename_and_mime_in_multipart(
        self,
        filename,
        guessed_type,
        buffer,
        expected_filename,
        expected_mime,
    ):
        """Имя и MIME файлов из буфера передаются в multipart."""
        mock_response = AsyncMock(status=200)
        mock_response.text.return_value = '{"token":"t"}'
        mock_cm = AsyncMock()
        mock_cm.__aenter__.return_value = mock_response
        mock_cm.__aexit__.return_value = False
        mock_session = Mock(spec=ClientSession, closed=False)
        mock_session.post.return_value = mock_cm
        conn, _bot = _make_connection_with_bot(session=mock_session)

        with patch(
            "maxapi.connection.base.mimetypes.guess_type",
            return_value=guessed_type,
        ):
            result = await conn.upload_file_buffer(
                filename=filename,
                url="https://upload.example.com",
                buffer=buffer,
                type=UploadType.FILE,
            )

        assert result == '{"token":"t"}'
        mock_session.post.assert_called_once()
        form = mock_session.post.call_args.kwargs["data"]
        ((disposition, headers, data),) = form._fields
        assert disposition["filename"] == expected_filename
        assert headers["Content-Type"] == expected_mime
        assert data == buffer

    @pytest.mark.asyncio
    async def test_unrecognizable_buffer_falls_back_to_type_wildcard(
        self,
    ):
        """PureError на неопознаваемом буфере не летит наружу.

        puremagic.magic_string бросает PureError (наследник
        LookupError), если тип буфера определить не удалось —
        должен сработать фоллбэк на mime-тип ``{type}/*``.
        """
        buffer = b"\x00\x01\x02unrecognizable-garbage"

        # Санити-проверка: буфер действительно не опознаётся
        with pytest.raises(puremagic.PureError):
            puremagic.magic_string(buffer[:4096])

        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.ok = True
        mock_response.text = AsyncMock(return_value='{"token":"t"}')

        mock_cm = AsyncMock()
        mock_cm.__aenter__.return_value = mock_response
        mock_cm.__aexit__.return_value = False

        mock_session = AsyncMock(spec=ClientSession)
        mock_session.closed = False
        mock_session.post = Mock(return_value=mock_cm)

        conn, _bot = _make_connection_with_bot(session=mock_session)

        with patch(
            "maxapi.connection.base.FormData",
        ) as mock_form_cls:
            result = await conn.upload_file_buffer(
                filename="sample",
                url="https://upload.example.com",
                buffer=buffer,
                type=UploadType.FILE,
            )

        assert result == '{"token":"t"}'
        add_field_kwargs = (
            mock_form_cls.return_value.add_field.call_args.kwargs
        )
        assert add_field_kwargs["content_type"] == "file/*"
        assert add_field_kwargs["filename"] == "sample"


def assert_invalid_type_error(exc_info, invalid_value: str) -> None:
    """Проверяет текст ошибки для невалидного type."""
    message = str(exc_info.value)
    assert "Неверный тип загружаемого файла" in message
    assert repr(invalid_value) in message
    assert "file" in message
    assert "image" in message
    assert "video" in message
    assert "audio" in message


class TestInputMediaTypeValidation:
    """Тесты валидации type в InputMedia."""

    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("file", UploadType.FILE),
            ("image", UploadType.IMAGE),
            ("video", UploadType.VIDEO),
            ("audio", UploadType.AUDIO),
        ],
    )
    def test_accepts_valid_string_type(
        self, tmp_path, monkeypatch, value, expected
    ):
        """Явно переданный строковый type валидируется без autodetect."""
        test_file = tmp_path / "sample.bin"
        test_file.write_bytes(b"fake-data")

        mock_detect = Mock(return_value=UploadType.FILE)
        monkeypatch.setattr(
            "maxapi.types.input_media.detect_file_type",
            mock_detect,
        )

        media = InputMedia(path=str(test_file), type=value)

        assert media.path == str(test_file)
        assert media.type == expected
        mock_detect.assert_not_called()

    def test_invalid_string_type_raises_value_error(self, tmp_path):
        """Невалидный строковый type вызывает ValueError со списком значений."""  # noqa: E501
        test_file = tmp_path / "sample.bin"
        test_file.write_bytes(b"fake-data")

        with pytest.raises(ValueError) as exc_info:  # noqa: PT011
            InputMedia(path=str(test_file), type="document")

        assert_invalid_type_error(exc_info, "document")

    @pytest.mark.parametrize(
        ("buffer", "filename", "expected_type"),
        [
            # PNG
            (
                b"\x89PNG\r\n\x1a\n" + b"\x00" * 100,
                "test.png",
                UploadType.IMAGE,
            ),
            # GIF
            (
                b"GIF89a" + b"\x00" * 100,
                "test.gif",
                UploadType.IMAGE,
            ),
            # PDF
            (
                b"%PDF-1.4\n" + b"\x00" * 100,
                "test.pdf",
                UploadType.FILE,
            ),
            # MP3
            (
                b"ID3" + b"\x00" * 100,
                "test.mp3",
                UploadType.AUDIO,
            ),
            # MP4
            (
                b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 100,
                "test.mp4",
                UploadType.VIDEO,
            ),
            # Random bytes
            (
                b"\x00\x00\x00\x18dcasdasd" + b"\x00" * 100,
                "test.bin",
                UploadType.FILE,
            ),
        ],
    )
    def test_none_type_detects_real_type_from_path(
        self,
        tmp_path,
        buffer,
        filename,
        expected_type,
    ):
        """Если type не передан, тип реально определяется по path."""
        file_path = tmp_path / filename
        file_path.write_bytes(buffer)

        media = InputMedia(path=str(file_path))

        assert media.path == str(file_path)
        assert media.type == expected_type

    def test_accepts_enum_type_without_autodetect(self, tmp_path, monkeypatch):
        """Явно переданный UploadType используется без autodetect."""
        test_file = tmp_path / "sample.bin"
        test_file.write_bytes(b"fake-data")

        mock_detect = Mock(return_value=UploadType.FILE)
        monkeypatch.setattr(
            "maxapi.types.input_media.detect_file_type",
            mock_detect,
        )

        media = InputMedia(path=str(test_file), type=UploadType.IMAGE)

        assert media.type == UploadType.IMAGE
        mock_detect.assert_not_called()


class TestInputMediaBufferTypeValidation:
    """Тесты валидации type в InputMediaBuffer."""

    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("file", UploadType.FILE),
            ("image", UploadType.IMAGE),
            ("video", UploadType.VIDEO),
            ("audio", UploadType.AUDIO),
        ],
    )
    def test_accepts_valid_string_type(self, monkeypatch, value, expected):
        """Явно переданный строковый type валидируется без autodetect."""
        mock_detect = Mock(return_value=UploadType.FILE)
        monkeypatch.setattr(
            "maxapi.types.input_media.detect_file_type",
            mock_detect,
        )

        media = InputMediaBuffer(
            buffer=b"fake-bytes",
            filename="sample.bin",
            type=value,
        )

        assert media.filename == "sample.bin"
        assert media.buffer == b"fake-bytes"
        assert media.type == expected
        mock_detect.assert_not_called()

    def test_invalid_string_type_raises_value_error(self):
        """Невалидный строковый type вызывает ValueError со списком значений."""  # noqa: E501
        with pytest.raises(ValueError) as exc_info:  # noqa: PT011
            InputMediaBuffer(
                buffer=b"fake-bytes",
                filename="sample.bin",
                type="document",
            )

        assert_invalid_type_error(exc_info, "document")

    @pytest.mark.parametrize(
        ("buffer", "expected_type"),
        [
            # PNG
            (
                b"\x89PNG\r\n\x1a\n" + b"\x00" * 100,
                UploadType.IMAGE,
            ),
            # GIF
            (
                b"GIF89a" + b"\x00" * 100,
                UploadType.IMAGE,
            ),
            # PDF
            (
                b"%PDF-1.4\n" + b"\x00" * 100,
                UploadType.FILE,
            ),
            # MP3
            (
                b"ID3" + b"\x00" * 100,
                UploadType.AUDIO,
            ),
            # MP4
            (
                b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 100,
                UploadType.VIDEO,
            ),
            # Random bytes
            (
                b"\x00\x00\x00\x18dcasdasd" + b"\x00" * 100,
                UploadType.FILE,
            ),
        ],
    )
    def test_none_type_detects_real_type_from_buffer(
        self, buffer, expected_type
    ):
        """Если type не передан, тип реально определяется по buffer."""
        media = InputMediaBuffer(buffer=buffer)

        assert media.buffer == buffer
        assert media.type == expected_type

    def test_default_upload_type_input_media_buffer(self, tmp_path):
        """
        Если mimetype не определился (None),
        для файла должен вернуться тип UploadType.FILE
        """
        media = InputMediaBuffer(
            buffer=b"fake-bytes",
            filename="sample.bin",
        )

        assert media.type == UploadType.FILE

    def test_default_upload_type_input_media(self, tmp_path):
        """
        Если mimetype не определился (None),
        для файла должен вернуться тип UploadType.FILE
        """
        test_file = tmp_path / "sample.bin"
        test_file.write_bytes(b"fake-data")

        media = InputMedia(path=test_file)

        assert media.type == UploadType.FILE
