
# Подключаем необходимые библиотеки
import argparse
import os
from pathlib import Path
from sklearn.datasets import load_iris


# Функция получения и сохранения набора данных Iris
def export_iris(raw_path, target_column, overwrite=False):
    raw_path = Path(raw_path)

    # Проверяем, что название целевого столбца не пустое
    if not target_column.strip():
        raise ValueError("TARGET_COLUMN must not be empty.")

    # Загружаем набор данных Iris в табличном формате
    iris = load_iris(as_frame=True)

    # Проверяем, что название целевого столбца
    # не совпадает с названием существующего признака
    if target_column in iris.data.columns:
        raise ValueError("TARGET_COLUMN {!r} conflicts with an Iris feature column.".format(target_column))

    # Защищаем существующий файл от случайной перезаписи
    if raw_path.exists() and not overwrite:
        raise FileExistsError("Raw CSV already exists at {}. Pass --overwrite to replace it.".format(raw_path))

    # Создаём копию таблицы с признаками цветков
    frame = iris.data.copy()

    # Преобразуем числовые метки в названия видов ирисов
    frame[target_column] = iris.target.map(
        lambda value: iris.target_names[int(value)]
    )

    # Создаём каталог для хранения данных
    raw_path.parent.mkdir(parents=True, exist_ok=True)

    # Сохраняем исходные данные в CSV без индексов строк
    frame.to_csv(raw_path, index=False)

    return frame


# Основная функция программы
def main():
    # Определяем пути к каталогу и исходному файлу
    data_dir = Path(os.getenv("DATA_DIR", "/home/DATA"))
    raw_path = Path(os.getenv("RAW_DATA_PATH", str(data_dir / "raw_data.csv")))

    # Указываем целевой признак — вид цветка
    target_column = os.getenv("TARGET_COLUMN", "species").strip()

    # Настраиваем аргумент для разрешения перезаписи файла
    parser = argparse.ArgumentParser()
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    # Запускаем экспорт данных и обрабатываем ошибки
    try:
        frame = export_iris(raw_path, target_column, args.overwrite)
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc))

    # Выводим информацию о сохранённых данных
    print("Exported {} Iris rows to {} (target: {}).".format(
        len(frame), raw_path, target_column
    ))


# Запускаем основную функцию
if __name__ == "__main__":
    main()
