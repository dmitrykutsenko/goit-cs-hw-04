import os
import time
import multiprocessing
from faker import Faker


# Генерація тестових файлів
def generate_fake_files(folder="texts_mp", num_files=20):
    """
    Генерує num_files текстових файлів у папці folder.
    """
    fake = Faker()
    os.makedirs(folder, exist_ok=True)
    for i in range(num_files):
        file_path = os.path.join(folder, f"file_{i+1}.txt")
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(fake.text(max_nb_chars=1000))
        except Exception as e:
            print(f"Помилка при створенні файлу {file_path}: {e}")


# Функція пошуку ключових слів
def search_in_files(files, keyword, queue):
    """
    Пошук ключового слова у списку файлів.
    Результати передаються через multiprocessing.Queue.
    """
    local_results = []
    local_count = 0
    for file_path in files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read().lower()
                occurrences = content.count(keyword.lower())
                if occurrences > 0:
                    local_results.append(file_path)
                    local_count += occurrences
        except Exception as e:
            print(f"Помилка при читанні файлу {file_path}: {e}")
    queue.put((keyword, local_results, local_count))


# Основна функція
def multiprocessing_search(folder="texts_mp", num_processes=4):
    """
    Запускає багатопроцесорний пошук ключових слів у файлах.
    """
    # Отримати список файлів
    files = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".txt")]
    if not files:
        print("Файли відсутні. Спочатку згенеруйте їх.")
        return {}

    # Розділити файли між процесами
    chunk_size = max(1, len(files) // num_processes)
    file_chunks = [files[i:i+chunk_size] for i in range(0, len(files), chunk_size)]

    results = {}
    counts = {}

    while True:
        keyword = input("Введіть ключове слово для пошуку (або 'exit' для виходу): ").strip()
        if keyword.lower() == "exit":
            break

        start_time = time.time()
        queue = multiprocessing.Queue()
        processes = []

        # Запуск процесів
        for chunk in file_chunks:
            p = multiprocessing.Process(target=search_in_files, args=(chunk, keyword, queue))
            processes.append(p)
            p.start()

        # Очікування завершення
        for p in processes:
            p.join()

        # Збір результатів
        all_files = []
        total_count = 0
        while not queue.empty():
            kw, files_found, count_found = queue.get()
            all_files.extend(files_found)
            total_count += count_found

        results.setdefault(keyword, []).extend(all_files)
        counts[keyword] = counts.get(keyword, 0) + total_count

        end_time = time.time()
        print(f"Пошук завершено за {end_time - start_time:.4f} секунд.")
        print(f"Слово '{keyword}' знайдено {counts.get(keyword, 0)} раз(ів) у всіх файлах.")
        print("Файли:", results.get(keyword, []))

    return results

    
# Запуск
if __name__ == "__main__":
    generate_fake_files(num_files=20)  # створюємо 20 тестових файлів
    final_results = multiprocessing_search(num_processes=4)
    print("\nФінальний словник результатів:")
    print(final_results)
