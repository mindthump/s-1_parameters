#!/usr/bin/env python3
import os
import argparse

def get_relative_path_parts(root_dir):
    """
    Recursively walks root_dir and returns a list of lists containing
    the relative path segments for each file, excluding:
      - Files named '_DS_Store' or '.DS_Store'
      - Files whose first path segment is 'iTunes', 'Music', or 'Audio Music Apps'
    """
    files_parts = []
    ignore_files = {'_DS_Store', '.DS_Store'}
    ignore_folders = {'iTunes', 'Music', 'Audio Music Apps'}

    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename in ignore_files:
                continue
            full_path = os.path.join(dirpath, filename)
            rel_path = os.path.relpath(full_path, root_dir)
            parts = rel_path.split(os.sep)
            # Only ignore the file if its first path segment is one of the ignore_folders.
            if parts and parts[0] in ignore_folders:
                continue
            files_parts.append(parts)
    return files_parts

def pad_path_parts(files_parts):
    """
    Given a list of file path parts lists, determine the maximum depth and pad
    each list on the left with empty strings so that all lists have the same length.
    This ensures that the file name (the last component) will always fall in the same column.
    """
    if not files_parts:
        return []

    max_depth = max(len(parts) for parts in files_parts)
    padded_paths = []
    for parts in files_parts:
        num_padding = max_depth - len(parts)
        padded = [''] * num_padding + parts
        padded_paths.append(padded)
    return padded_paths

def add_extension_column(padded_paths):
    """
    For each padded path, split the last element (file name) into its base name and extension.
    Replace the last element with the base name and append a new column for the extension.
    """
    extended_paths = []
    for parts in padded_paths:
        file_with_ext = parts[-1]
        base, ext = os.path.splitext(file_with_ext)
        # Remove the leading dot for the extension, if present.
        ext = ext[1:] if ext.startswith('.') else ext
        new_parts = parts[:-1] + [base, ext]
        extended_paths.append(new_parts)
    return extended_paths

def write_to_csv(extended_paths, output_file):
    """
    Write a header row followed by each extended path row to the output CSV file.
    Each row is tab-delimited.

    The header row consists of blank cells for all columns except the last two,
    where the second-to-last column is labeled 'File' (base file name) and the
    last column is labeled 'Ext' (file extension).

    If no files are found, the header will have two columns: 'File' and 'Ext'.
    """
    # Determine the number of columns.
    if extended_paths:
        column_count = max(len(parts) for parts in extended_paths)
    else:
        column_count = 2

    # Create header row.
    header = [''] * (column_count - 2) + ['File', 'Ext']

    with open(output_file, 'w', newline='') as f:
        # Write header row.
        f.write("\t".join(header) + "\n")
        # Write each file row.
        for parts in extended_paths:
            line = "\t".join(parts)
            f.write(line + "\n")

def main():
    parser = argparse.ArgumentParser(
        description='Generate a recursive file list with paths right-justified using tabs, '
                    'splitting the file extension into a separate column.'
    )
    parser.add_argument('directory', help='The root directory to scan for files.')
    parser.add_argument('-o', '--output', default='file_list.csv', help='Output CSV filename (default: file_list.csv)')

    args = parser.parse_args()
    root_dir = args.directory
    output_file = args.output

    # Get file paths split into parts while applying ignore rules.
    files_parts = get_relative_path_parts(root_dir)

    # Pad the paths so that file names align.
    padded_paths = pad_path_parts(files_parts)

    # Separate the file extension from the base file name.
    extended_paths = add_extension_column(padded_paths)

    # Write the header and extended paths to the output CSV file.
    write_to_csv(extended_paths, output_file)
    print(f"File list written to '{output_file}'.")

if __name__ == '__main__':
    main()
