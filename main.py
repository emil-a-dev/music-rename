from pathlib import Path
from mutagen import File as MFile
from mutagen.id3 import ID3, TIT2, TPE1, ID3NoHeaderError
from mutagen.mp4 import MP4
from mutagen.flac import FLAC

# Папка с музыкой
MUSIC_DIR = Path("music")

AUDIO_EXTS = {".mp3", ".m4a", ".mp4", ".aac", ".flac", ".ogg", ".oga", ".wav"}

def update_tags(path: Path, artist_value: str):
    ext = path.suffix.lower()
    filename_title = path.stem

    if ext == ".mp3":
        try:
            tags = ID3(path)
        except ID3NoHeaderError:
            tags = ID3()

        title = tags.get("TIT2").text[0] if tags.get("TIT2") else filename_title
        tags["TIT2"] = TIT2(encoding=3, text=title)
        tags["TPE1"] = TPE1(encoding=3, text=artist_value)
        tags.save(path)
        return f"MP3: {title} → artist='{artist_value}'"

    elif ext in {".m4a", ".mp4", ".aac"}:
        mp4 = MP4(path)
        title = mp4.tags.get("\xa9nam", [filename_title])[0] if mp4.tags else filename_title
        mp4["\xa9nam"] = [title]
        mp4["\xa9ART"] = [artist_value]
        mp4.save()
        return f"M4A: {title} → artist='{artist_value}'"

    elif ext == ".flac":
        fl = FLAC(path)
        title = fl.get("title", [filename_title])[0]
        fl["title"] = title
        fl["artist"] = artist_value
        fl.save()
        return f"FLAC: {title} → artist='{artist_value}'"

    elif ext in {".ogg", ".oga"}:
        ogg = MFile(path)
        if ogg.tags is None:
            ogg.add_tags()
        title = ogg.tags.get("title", [filename_title])[0]
        ogg.tags["title"] = [title]
        ogg.tags["artist"] = [artist_value]
        ogg.save()
        return f"OGG: {title} → artist='{artist_value}'"

    elif ext == ".wav":
        wav = MFile(path)
        if wav is None:
            return "WAV: не удалось прочитать"
        if wav.tags is None:
            wav.add_tags()
        wav.tags["INAM"] = filename_title
        wav.tags["IART"] = artist_value
        wav.save()
        return f"WAV: {filename_title} → artist='{artist_value}'"

    return None


def main():
    if not MUSIC_DIR.exists():
        print("❌ Папка 'music' не найдена. Создайте её рядом со скриптом и положите туда треки.")
        return

    artist_value = input("Введите надпись для поля Автор/Исполнитель: ").strip()
    if not artist_value:
        print("❌ Надпись не может быть пустой.")
        return

    files = [p for p in MUSIC_DIR.iterdir() if p.suffix.lower() in AUDIO_EXTS]
    if not files:
        print("❌ В папке 'music' нет подходящих аудиофайлов.")
        return

    print(f"\nНайдено файлов: {len(files)}")
    for f in files:
        try:
            msg = update_tags(f, artist_value)
            if msg:
                print(f"✔️ {msg}")
        except Exception as e:
            print(f"⚠️ Ошибка в {f.name}: {e}")

    print("\n✅ Готово. Теперь при отправке в Telegram сверху будет название, а снизу — твоя надпись в поле Автор.")


if __name__ == "__main__":
    main()