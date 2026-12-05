#include "safespace.h"
#include <sys/statvfs.h>

void emergency_mode(char path[])
{
    struct statvfs disk;

    if (statvfs("/", &disk) != 0)
    {
        printf("\nUnable to check system storage.\n");
        return;
    }

    unsigned long long total =
        (unsigned long long)disk.f_blocks * disk.f_frsize;

    unsigned long long free_space =
        (unsigned long long)disk.f_bavail * disk.f_frsize;

    unsigned long long used =
        total - ((unsigned long long)disk.f_bfree * disk.f_frsize);

    double percentage = (double)used / total * 100;

    int duplicate_pairs = 0;
    unsigned long long duplicate_savings = 0;

    struct CleanupSummary cleanup = {0};

    printf("\n========================================\n");
    printf("        SAFESPACE EMERGENCY MODE\n");
    printf("========================================\n");

    printf("\nSYSTEM STORAGE ASSESSMENT\n");

    printf("Storage Usage: %.2f%%\n", percentage);

    printf("Available Space: %.2f GB\n",
           free_space / (1024.0 * 1024 * 1024));

    if (percentage >= 95)
    {
        printf("\nRISK LEVEL: CRITICAL\n");
        printf("Immediate storage attention is required.\n");
    }
    else if (percentage >= 85)
    {
        printf("\nRISK LEVEL: HIGH\n");
        printf("System storage is running low.\n");
    }
    else if (percentage >= 70)
    {
        printf("\nRISK LEVEL: NOTICE\n");
        printf("System storage usage is above the normal threshold.\n");
    }
    else
    {
        printf("\nRISK LEVEL: NORMAL\n");
        printf("System storage condition is healthy.\n");
    }

    printf("\nSTARTING GUARDIAN ASSESSMENT...\n");

    /* CLEANUP ASSESSMENT */

    printf("\n[1] CLEANUP ANALYSIS\n");

    printf("Scanning selected folder: %s\n", path);

    get_cleanup_summary(path, &cleanup);

    printf("\nCleanup Findings:\n");

    printf("Empty files: %d\n", cleanup.empty_files);
    printf("Large files: %d\n", cleanup.large_files);
    printf("Temporary files: %d\n", cleanup.temporary_files);

    printf("Temporary space to review: %.2f MB\n",
           cleanup.temporary_file_bytes / (1024.0 * 1024));

    printf("Inaccessible paths: %d\n",
           cleanup.inaccessible_paths);

    /* DUPLICATE ASSESSMENT */

    printf("\n[2] DUPLICATE ANALYSIS\n");

    get_duplicate_summary(
        path,
        &duplicate_pairs,
        &duplicate_savings
    );

    printf("Duplicate pairs found: %d\n", duplicate_pairs);

    printf("Potential duplicate savings: %.2f MB\n",
           duplicate_savings / (1024.0 * 1024));

    /* FOLDER-SPECIFIC GUARDIAN ASSESSMENT */

    printf("\n[3] FOLDER-SPECIFIC GUARDIAN ASSESSMENT\n");

    int duplicate_points = duplicate_pairs * 5;
    if (duplicate_points > 25)
        duplicate_points = 25;

    int temporary_points = cleanup.temporary_files * 4;
    if (temporary_points > 20)
        temporary_points = 20;

    int empty_points = cleanup.empty_files;
    if (empty_points > 10)
        empty_points = 10;

    int large_points = cleanup.large_files * 2;
    if (large_points > 10)
        large_points = 10;

    int inaccessible_points = cleanup.inaccessible_paths * 5;
    if (inaccessible_points > 20)
        inaccessible_points = 20;

    double duplicate_savings_mb =
        duplicate_savings / (1024.0 * 1024.0);

    int savings_points = 0;

    if (duplicate_savings_mb >= 100)
        savings_points = 10;
    else if (duplicate_savings_mb >= 50)
        savings_points = 5;
    else if (duplicate_savings_mb >= 10)
        savings_points = 2;
    else if (duplicate_savings_mb > 0)
        savings_points = 1;

    double guardian_score =
        duplicate_points +
        temporary_points +
        empty_points +
        large_points +
        inaccessible_points +
        savings_points;

    if (guardian_score > 100)
        guardian_score = 100;

    printf("\nFolder Risk Factors:\n");

    printf("Duplicate files:       +%d points\n",
           duplicate_points);

    printf("Temporary files:      +%d points\n",
           temporary_points);

    printf("Empty files:          +%d points\n",
           empty_points);

    printf("Large files:          +%d points\n",
           large_points);

    printf("Inaccessible paths:   +%d points\n",
           inaccessible_points);

    printf("Duplicate space:      +%d points\n",
           savings_points);

    printf("\nFolder Guardian Score: %.2f / 100\n",
           guardian_score);

    printf("\nFOLDER RISK LEVEL: ");

    if (guardian_score >= 70)
    {
        printf("CRITICAL\n");
        printf("This folder has significant storage concerns.\n");
    }
    else if (guardian_score >= 40)
    {
        printf("HIGH\n");
        printf("Several storage concerns require review.\n");
    }
    else if (guardian_score >= 20)
    {
        printf("NOTICE\n");
        printf("Some storage concerns need attention.\n");
    }
    else
    {
        printf("NORMAL\n");
        printf("Few or no significant storage concerns detected.\n");
    }

    /* GUARDIAN RECOMMENDATIONS */

    printf("\n[4] INTELLIGENT GUARDIAN RECOMMENDATIONS\n");

    if (percentage >= 95)
    {
        printf("[CRITICAL] System storage is almost full.\n");
        printf("Review storage immediately.\n");
    }
    else if (percentage >= 85)
    {
        printf("[HIGH] Storage usage is very high.\n");
        printf("Prioritize reviewing unnecessary files.\n");
    }

    if (duplicate_pairs > 0)
    {
        printf("[MEDIUM] Duplicate files detected.\n");
        printf("Review duplicate files to identify possible savings.\n");
    }

    if (cleanup.temporary_files > 0)
    {
        printf("[MEDIUM] Temporary files detected.\n");
        printf("Review them before removing anything.\n");
    }

    if (cleanup.empty_files > 0)
    {
        printf("[LOW] Empty files detected.\n");
        printf("Check whether these files are still needed.\n");
    }

    if (cleanup.large_files > 0)
    {
        printf("[LOW] Large files detected.\n");
        printf("Review their purpose before taking action.\n");
    }

    if (cleanup.inaccessible_paths > 0)
    {
        printf("[NOTICE] Some paths could not be accessed.\n");
        printf("Check their permissions before further analysis.\n");
    }

    if (duplicate_pairs == 0 &&
        cleanup.temporary_files == 0 &&
        cleanup.empty_files == 0 &&
        cleanup.large_files == 0 &&
        cleanup.inaccessible_paths == 0 &&
        percentage < 85)
    {
        printf("No significant cleanup concerns were detected.\n");
    }

    printf("\n========================================\n");
    printf("       GUARDIAN ASSESSMENT COMPLETE\n");
    printf("========================================\n");

    printf("No files have been deleted or modified.\n");
    printf("All recommendations require user review.\n");
}
