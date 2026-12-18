#include <stdio.h>
#include <string.h>

#define MAX 20

typedef struct {
    int start;          // 起始地址
    int size;           // 分区大小
    int used;           // 0-空闲 1-已分配
    char name[20];      // 作业名
} Block;

Block mem[MAX];
int count = 0;

/* 打印空闲区说明表 */
void printFreeTable() {
    printf("\n空闲区说明表：\n");
    printf("起始地址\t长度\t状态\n");
    for (int i = 0; i < count; i++) {
        if (!mem[i].used) {
            printf("%5dK\t%5dK\t未分配\n", mem[i].start, mem[i].size);
        }
    }
}

/* 打印已分配区说明表 */
void printUsedTable() {
    printf("\n已分配区说明表：\n");
    printf("作业名\t起始地址\t长度\n");
    for (int i = 0; i < count; i++) {
        if (mem[i].used) {
            printf("%s\t%5dK\t\t%5dK\n",
                   mem[i].name, mem[i].start, mem[i].size);
        }
    }
}

/* 最佳适应算法分配 */
void allocate() {
    char name[20];
    int size;

    printf("\n请输入作业名：");
    scanf("%19s", name);
    printf("请输入申请内存大小(KB)：");
    scanf("%d", &size);

    int best = -1;
    for (int i = 0; i < count; i++) {
        if (!mem[i].used && mem[i].size >= size) {
            if (best == -1 || mem[i].size < mem[best].size)
                best = i;
        }
    }

    if (best == -1) {
        printf("分配失败：无合适空闲区\n");
        return;
    }

    Block newBlock;
    newBlock.start = mem[best].start;
    newBlock.size = size;
    newBlock.used = 1;
    strcpy(newBlock.name, name);

    mem[best].start += size;
    mem[best].size -= size;

    mem[count++] = newBlock;

    printf("作业 %s 分配成功\n", name);
}

/* 内存回收并合并 */
void release() {
    char name[20];
    printf("\n请输入要释放的作业名：");
    scanf("%19s", name);

    for (int i = 0; i < count; i++) {
        if (mem[i].used && strcmp(mem[i].name, name) == 0) {
            mem[i].used = 0;
            printf("作业 %s 已释放\n", name);

            /* 合并相邻空闲区 */
            for (int j = 0; j < count; j++) {
                if (i != j && !mem[j].used) {
                    if (mem[i].start + mem[i].size == mem[j].start) {
                        mem[i].size += mem[j].size;
                        mem[j] = mem[count - 1];
                        count--;
                    }
                    else if (mem[j].start + mem[j].size == mem[i].start) {
                        mem[j].size += mem[i].size;
                        mem[i] = mem[count - 1];
                        count--;
                    }
                }
            }
            return;
        }
    }

    printf("未找到该作业\n");
}

int main() {
    int choice;

    /* ========= 按题目给定状态初始化 ========= */

    /* 已分配区 */
    mem[count++] = (Block){0,   10, 1, "OS"};
    mem[count++] = (Block){10,  10, 1, "J1"};
    mem[count++] = (Block){20,  25, 1, "J4"};
    mem[count++] = (Block){65,  45, 1, "J2"};

    /* 空闲区 */
    mem[count++] = (Block){45,  20, 0, ""};
    mem[count++] = (Block){110, 146, 0, ""};

    printf("主存最佳适应算法分配与回收模拟\n");

    while (1) {
        printf("\n============================\n");
        printf("1. 作业申请\n");
        printf("2. 作业释放\n");
        printf("3. 显示空闲区说明表\n");
        printf("4. 显示已分配区说明表\n");
        printf("0. 退出\n");
        printf("============================\n");
        printf("请选择操作：");
        if (scanf("%d", &choice) != 1) return 0;

        switch (choice) {
            case 1: allocate(); break;
            case 2: release(); break;
            case 3: printFreeTable(); break;
            case 4: printUsedTable(); break;
            case 0: return 0;
            default: printf("输入错误\n");
        }
    }
}
