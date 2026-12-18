#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// 快速排序函数
void quickSort(int arr[], int left, int right) {
    if (left >= right) return;
    int i = left, j = right, pivot = arr[left];
    while (i < j) {
        while (i < j && arr[j] >= pivot) j--;
        if (i < j) arr[i++] = arr[j];
        while (i < j && arr[i] <= pivot) i++;
        if (i < j) arr[j--] = arr[i];
    }
    arr[i] = pivot;
    quickSort(arr, left, i - 1);
    quickSort(arr, i + 1, right);
}

// 打印数组
void printArray(int arr[], int size) {
    for (int i = 0; i < size; i++) {
        printf("%d ", arr[i]);
    }
    printf("\n");
}

// 主函数
int main() {
    int n;

    printf("请输入元素个数: ");
    scanf("%d", &n);

    // 动态分配数组内存
    int *arr = (int *)malloc(n * sizeof(int));
    if (!arr) {
        printf("内存分配失败！\n");
        return -1;
    }

    printf("请输入 %d 个整数:\n", n);
    for (int i = 0; i < n; i++) {
        scanf("%d", &arr[i]);
    }

    printf("原始数组: ");
    printArray(arr, n);

    // 测量排序时间
    clock_t start = clock();
    quickSort(arr, 0, n - 1);
    clock_t end = clock();

    printf("排序后数组: ");
    printArray(arr, n);

    // 输出时间复杂度分析
    printf("排序耗时: %.5f秒\n", (double)(end - start) / CLOCKS_PER_SEC);

    // 释放动态内存
    free(arr);
    return 0;
}
