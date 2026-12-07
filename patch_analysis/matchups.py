import os
import hashlib
from collections import defaultdict

def calculate_file_hash(file_path):
    """Calculate the SHA-256 hash of a file."""
    hash_sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536*32), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

def find_duplicates_and_uniques(folder1, folder2):
    """Find duplicate and unique files between two folders."""
    folder1_files = defaultdict(list)
    folder2_files = defaultdict(list)

    # Collect files from the first folder and its subfolders, ignoring specified conditions
    for root, _, files in os.walk(folder1):
        if "Usher.library" in root:
            continue
        for file in files:
            if file.startswith("._"):
                continue
            file_path = os.path.join(root, file)
            file_size = os.path.getsize(file_path)
            file_key = (file, file_size)  # (base name, size)
            folder1_files[file_key].append(file_path)
            print("1: {}".format(file_path))

    # Collect files from the second folder and its subfolders, ignoring specified conditions
    for root, _, files in os.walk(folder2):
        if "Usher.library" in root:
            continue
        for file in files:
            if file.startswith("._"):
                continue
            file_path = os.path.join(root, file)
            file_size = os.path.getsize(file_path)
            file_key = (file, file_size)  # (base name, size)
            folder2_files[file_key].append(file_path)
            print("2: {}".format(file_path))

    duplicates = []
    unmatched_folder1 = set(folder1_files.keys())
    unmatched_folder2 = set(folder2_files.keys())

    # Find duplicates based on filename and size
    for file_key in unmatched_folder1.intersection(unmatched_folder2):
        for path1 in folder1_files[file_key]:
            for path2 in folder2_files[file_key]:
                duplicates.append((path1, path2))
                print("{} == {}".format(path1, path2))
        unmatched_folder1.remove(file_key)
        unmatched_folder2.remove(file_key)

    # Use hash for unmatched files
    unmatched_folder1_files = [(key, path) for key in unmatched_folder1 for path in folder1_files[key]]
    unmatched_folder2_files = [(key, path) for key in unmatched_folder2 for path in folder2_files[key]]

    folder1_hashes = {}
    for _, file_path in unmatched_folder1_files:
        file_hash = calculate_file_hash(file_path)
        print("H1: {} = {}".format(file_path, file_hash))
        if file_hash not in folder1_hashes:
            folder1_hashes[file_hash] = []
        folder1_hashes[file_hash].append(file_path)

    for _, file_path in unmatched_folder2_files:
        file_hash = calculate_file_hash(file_path)
        print("H2: {} = {}".format(file_path, file_hash))
        if file_hash in folder1_hashes:
            for matched_path in folder1_hashes[file_hash]:
                duplicates.append((matched_path, file_path))

    unique_folder1 = [path for key in unmatched_folder1 for path in folder1_files[key] if key not in folder2_files]
    unique_folder2 = [path for key in unmatched_folder2 for path in folder2_files[key] if key not in folder1_files]

    return duplicates, unique_folder1, unique_folder2

if __name__ == "__main__":
    # folder1 = input("Enter the path to the first folder: ")
    # folder2 = input("Enter the path to the second folder: ")
    folder1 = "/Volumes/Attic"
    folder2 = "/Users/ed/Movies/Movies & TV"

    duplicates, unique_folder1, unique_folder2 = find_duplicates_and_uniques(folder1, folder2)

    if duplicates:
        print("Duplicate files found:")
        for file1, file2 in duplicates:
            print(f'Duplicate: "{file1}" and "{file2}"')
    else:
        print("No duplicate files found.")

    if unique_folder1:
        print("\nFiles in the first folder without duplicates:")
        for file in unique_folder1:
            print(f'"{file}"')
    else:
        print("\nNo unique files in the first folder.")

    if unique_folder2:
        print("\nFiles in the second folder without duplicates:")
        for file in unique_folder2:
            print(f'"{file}"')
    else:
        print("\nNo unique files in the second folder.")