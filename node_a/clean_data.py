
# Подключаем библиотеки для работы с файлами и таблицами
import os
from pathlib import Path
import pandas as pd


# Функция очистки таблицы
def clean_frame(frame, target_column):

    # Создаём копию исходных данных
    cleaned = frame.copy()

    # Перебираем все текстовые столбцы таблицы
    for column in cleaned.select_dtypes(
        include=["object", "string"]
    ).columns:

        # Удаляем лишние пробелы и приводим текст
        # к нижнему регистру
        cleaned[column] = cleaned[column].astype(
            "string"
        ).str.strip().str.lower()

        # Заменяем пустые строки на пропущенные значения
        cleaned[column] = cleaned[column].replace("", pd.NA)

    # Удаляем пустые и неполные строки
    # После удаления обновляем индексы таблицы
    cleaned = cleaned.dropna(how="all").dropna().reset_index(drop=True)

    # Проверяем, остались ли данные после очистки
    if cleaned.empty:
        raise ValueError("No rows remain after removing blank or incomplete rows.")

    # Проверяем наличие целевого столбца
    if target_column not in cleaned.columns:
        raise ValueError(
            "Target column {!r} is missing. Available columns: {}".format(
                target_column,
                ", ".join(map(str, cleaned.columns))
            )
        )

    # Для классификации необходимо минимум два класса
    if cleaned[target_column].nunique(dropna=True) < 2:
        raise ValueError("The target column must contain at least two classes after cleaning.")

    return cleaned


# Функция чтения, очистки и сохранения CSV
def clean_csv(raw_path, clean_path, target_column):

    # Преобразуем пути к файлам
    raw_path = Path(raw_path)
    clean_path = Path(clean_path)

    # Проверяем наличие исходного файла
    if not raw_path.is_file():
        raise FileNotFoundError(
            "Raw CSV not found at {}. Run download_dataset.py or place a raw CSV there first.".format(raw_path)
        )

    # Загружаем исходную таблицу
    frame = pd.read_csv(raw_path, skip_blank_lines=False)

    # Вызываем функцию очистки
    cleaned = clean_frame(frame, target_column)

    # Создаём каталог для результата
    clean_path.parent.mkdir(parents=True, exist_ok=True)

    # Сохраняем очищенные данные
    cleaned.to_csv(clean_path, index=False)

    return cleaned


# Основная функция программы
def main():

    # Определяем пути к исходным и очищенным данным
    data_dir = Path(os.getenv("DATA_DIR", "/home/DATA"))
    raw_path = Path(os.getenv("RAW_DATA_PATH", str(data_dir / "raw_data.csv")))
    clean_path = Path(os.getenv("CLEAN_DATA_PATH", str(data_dir / "clean_data.csv")))

    # Определяем название целевого столбца
    target_column = os.getenv("TARGET_COLUMN", "species").strip()

    # Запускаем очистку и обрабатываем возможные ошибки
    try:
        cleaned = clean_csv(raw_path, clean_path, target_column)
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc))

    # Выводим количество обработанных строк
    print("Cleaned {} rows and saved {}.".format(
        len(cleaned), clean_path
    ))


# Запускаем программу
if __name__ == "__main__":
    main()
