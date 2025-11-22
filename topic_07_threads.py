import os
import threading
import time
from faker import Faker

# Генерація тестових файлів
def generate_fake_files(folder="texts", num_files=20):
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
def search_in_files(files, keywords, results, counts, lock):
    """
    Шукає ключові слова у списку файлів.
    Записує результати у словники results та counts.
    """
    for file_path in files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read().lower()
                for kw in keywords:
                    occurrences = content.count(kw.lower())
                    if occurrences > 0:
                        with lock:
                            results.setdefault(kw, []).append(file_path)
                            counts[kw] = counts.get(kw, 0) + occurrences
        except Exception as e:
            print(f"Помилка при читанні файлу {file_path}: {e}")


# Основна функція для потоків
def threaded_search(folder="texts", num_threads=4):
    """
    Запускає багатопотоковий пошук ключових слів у файлах.
    """
    # Отримати список файлів
    files = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".txt")]
    if not files:
        print("Файли відсутні. Спочатку згенеруйте їх.")
        return {}

    # Розділити файли між потоками
    chunk_size = max(1, len(files) // num_threads)
    file_chunks = [files[i:i+chunk_size] for i in range(0, len(files), chunk_size)]

    results = {}
    counts = {}
    lock = threading.Lock()

    while True:
        keyword = input("Введіть ключове слово для пошуку (або 'exit' для виходу): ").strip()
        if keyword.lower() == "exit":
            break

        start_time = time.time()
        threads = []

        # Запуск потоків
        for chunk in file_chunks:
            t = threading.Thread(target=search_in_files, args=(chunk, [keyword], results, counts, lock))
            threads.append(t)
            t.start()

        # Очікування завершення
        for t in threads:
            t.join()

        end_time = time.time()
        print(f"Пошук завершено за {end_time - start_time:.4f} секунд.")
        print(f"Слово '{keyword}' знайдено {counts.get(keyword, 0)} раз(ів) у всіх файлах.")
        print("Файли:", results.get(keyword, []))

    return results


# Запуск
if __name__ == "__main__":
    generate_fake_files(num_files=20)  # створюємо 20 тестових файлів
    final_results = threaded_search(num_threads=4)
    print("\nФінальний словник результатів:")
    print(final_results)
