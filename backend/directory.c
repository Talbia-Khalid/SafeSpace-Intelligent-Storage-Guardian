#include "safespace.h"
#include <dirent.h>
#include <sys/stat.h>
#include <string.h>
#include <ctype.h>

#define MAX_LARGEST_FILES 5

unsigned long long total_size = 0;
int file_count = 0;
int folder_count = 0;

/* File type counters */

int image_count = 0;
int video_count = 0;
int audio_count = 0;
int document_count = 0;
int archive_count = 0;
int code_count = 0;
int other_count = 0;

/* Store the five largest files */

struct LargestFile
{
    char path[1024];
    unsigned long long size;
};

struct LargestFile largest_files[MAX_LARGEST_FILES];

/* Reset all counters */

void reset_directory_data()
{
    total_size = 0;
    file_count = 0;
    folder_count = 0;

    image_count = 0;
    video_count = 0;
    audio_count = 0;
    document_count = 0;
    archive_count = 0;
    code_count = 0;
    other_count = 0;

    for (int i = 0; i < MAX_LARGEST_FILES; i++)
    {
        largest_files[i].size = 0;
        largest_files[i].path[0] = '\0';
    }
}

/* Convert file extension to lowercase */

void get_extension(char filename[], char extension[])
{
    char *dot = strrchr(filename, '.');

    if (dot == NULL || dot == filename)
    {
        strcpy(extension, "");
        return;
    }

    int i = 0;

    dot++;

    while (dot[i] != '\0' && i < 19)
    {
        extension[i] = tolower((unsigned char)dot[i]);
        i++;
    }

    extension[i] = '\0';
}

/* Identify file type */

void count_file_type(char filename[])
{
    char extension[20];

    get_extension(filename, extension);

    if (
        strcmp(extension, "jpg") == 0 ||
        strcmp(extension, "jpeg") == 0 ||
        strcmp(extension, "png") == 0 ||
        strcmp(extension, "gif") == 0 ||
        strcmp(extension, "bmp") == 0 ||
        strcmp(extension, "webp") == 0 ||
        strcmp(extension, "svg") == 0
    )
    {
        image_count++;
    }
    else if (
        strcmp(extension, "mp4") == 0 ||
        strcmp(extension, "mkv") == 0 ||
        strcmp(extension, "avi") == 0 ||
        strcmp(extension, "mov") == 0 ||
        strcmp(extension, "webm") == 0
    )
    {
        video_count++;
    }
    else if (
        strcmp(extension, "mp3") == 0 ||
        strcmp(extension, "wav") == 0 ||
        strcmp(extension, "flac") == 0 ||
        strcmp(extension, "aac") == 0 ||
        strcmp(extension, "ogg") == 0
    )
    {
        audio_count++;
    }
    else if (
        strcmp(extension, "pdf") == 0 ||
        strcmp(extension, "doc") == 0 ||
        strcmp(extension, "docx") == 0 ||
        strcmp(extension, "txt") == 0 ||
        strcmp(extension, "rtf") == 0 ||
        strcmp(extension, "xls") == 0 ||
        strcmp(extension, "xlsx") == 0 ||
        strcmp(extension, "ppt") == 0 ||
        strcmp(extension, "pptx") == 0 ||
        strcmp(extension, "csv") == 0
    )
    {
        document_count++;
    }
    else if (
        strcmp(extension, "zip") == 0 ||
        strcmp(extension, "tar") == 0 ||
        strcmp(extension, "gz") == 0 ||
        strcmp(extension, "7z") == 0 ||
        strcmp(extension, "rar") == 0
    )
    {
        archive_count++;
    }
    else if (
        strcmp(extension, "c") == 0 ||
        strcmp(extension, "h") == 0 ||
        strcmp(extension, "cpp") == 0 ||
        strcmp(extension, "py") == 0 ||
        strcmp(extension, "java") == 0 ||
        strcmp(extension, "js") == 0 ||
        strcmp(extension, "html") == 0 ||
        strcmp(extension, "css") == 0
    )
    {
        code_count++;
    }
    else
    {
        other_count++;
    }
}

/* Keep the five largest files */

void update_largest_files(char path[], unsigned long long size)
{
    for (int i = 0; i < MAX_LARGEST_FILES; i++)
    {
        if (size > largest_files[i].size)
        {
            for (int j = MAX_LARGEST_FILES - 1; j > i; j--)
            {
                largest_files[j] = largest_files[j - 1];
            }

            largest_files[i].size = size;

            snprintf(
                largest_files[i].path,
                sizeof(largest_files[i].path),
                "%s",
                path
            );

            break;
        }
    }
}

/* Recursively scan folders */

void scan_directory(char path[])
{
    DIR *dir;
    struct dirent *entry;
    struct stat info;

    dir = opendir(path);

    if (dir == NULL)
    {
        printf("Cannot open folder: %s\n", path);
        return;
    }

    while ((entry = readdir(dir)) != NULL)
    {
        if (
            strcmp(entry->d_name, ".") == 0 ||
            strcmp(entry->d_name, "..") == 0
        )
        {
            continue;
        }

        char full_path[1024];

        snprintf(
            full_path,
            sizeof(full_path),
            "%s/%s",
            path,
            entry->d_name
        );

        if (lstat(full_path, &info) != 0)
        {
            continue;
        }

        if (S_ISDIR(info.st_mode))
        {
            folder_count++;
            scan_directory(full_path);
        }
        else if (S_ISREG(info.st_mode))
        {
            file_count++;

            total_size += info.st_size;

            count_file_type(entry->d_name);

            update_largest_files(
                full_path,
                (unsigned long long)info.st_size
            );
        }
    }

    closedir(dir);
}

/* Analyze selected directory */

void analyze_directory(char path[])
{
    reset_directory_data();

    printf("\nScanning folder...\n");

    scan_directory(path);

    printf("\n===== DIRECTORY ANALYSIS =====\n");

    printf("Folder: %s\n", path);

    printf("Total Files: %d\n", file_count);

    printf("Total Subfolders: %d\n", folder_count);

    printf(
        "Total Size: %.2f MB\n",
        total_size / (1024.0 * 1024)
    );

    printf("\n===== FILE TYPE ANALYSIS =====\n");

    printf("FILE_TYPE|Images|%d\n", image_count);
    printf("FILE_TYPE|Videos|%d\n", video_count);
    printf("FILE_TYPE|Audio|%d\n", audio_count);
    printf("FILE_TYPE|Documents|%d\n", document_count);
    printf("FILE_TYPE|Archives|%d\n", archive_count);
    printf("FILE_TYPE|Code|%d\n", code_count);
    printf("FILE_TYPE|Other|%d\n", other_count);

    printf("\n===== FIVE LARGEST FILES =====\n");

    for (int i = 0; i < MAX_LARGEST_FILES; i++)
    {
        if (largest_files[i].size > 0)
        {
            printf(
                "%d. %.2f MB - %s\n",
                i + 1,
                largest_files[i].size / (1024.0 * 1024),
                largest_files[i].path
            );
        }
    }

    printf("================================\n");
}
