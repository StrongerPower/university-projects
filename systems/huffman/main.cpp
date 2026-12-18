#define _CRT_SECURE_NO_WARNINGS
#include <stdio.h>
#include <stdlib.h>
#include <string.h>


#define PATH "./%s.txt"
#define MAX_NODES 128    // 最大节点数量
#define MAX_CODE_LEN 128 // 最大编码长度

typedef struct Node {
    char ch;             // 字符
    int freq;            // 频率
    struct Node* left;   // 左子节点
    struct Node* right;  // 右子节点
} Node;

// 优先级队列（最小堆）的结构
typedef struct PriorityQueue {
    Node* data[MAX_NODES];
    int size;
} PriorityQueue;


// 创建一个新节点
Node* createNode(char ch, int freq) {
    Node* node = (Node*)malloc(sizeof(Node));
    //节点数据初始化
    node->ch = ch;
    node->freq = freq;
    node->left = node->right = NULL;
    return node;
}

Node* createNode(char ch, int freq);
void initQueue(PriorityQueue* pq);
void enqueue(PriorityQueue* pq, Node* node);
Node* dequeue(PriorityQueue* pq);
Node* buildHuffmanTree(PriorityQueue* pq);
void generateCodes(Node* root, char* code, int depth, char codes[MAX_NODES][MAX_CODE_LEN]);
void saveHuffmanTree(Node* root, FILE* file);
Node* loadHuffmanTree(FILE* file);
void encodeString(const char* str, char codes[MAX_NODES][MAX_CODE_LEN], char* encoded);
void decodeString(const char* encoded, Node* root, char* decoded);

// 初始化函数
void Init(const char* freqFile, const char* treeFile) {
    // 构造文件的完整路径
    char filepath[256];
    sprintf(filepath, PATH, freqFile);

    FILE* input = fopen(filepath, "r");
    if (!input) {
        perror("无法打开字符频率文件");
        exit(1);
    }

    PriorityQueue pq;
    initQueue(&pq);

    char line[128];
    char ch;
    int freq;
    while (fgets(line, sizeof(line), input)) {
        sscanf(line, "%c:%d", &ch, &freq);
        enqueue(&pq, createNode(ch, freq));
    }
    fclose(input);

    Node* root = buildHuffmanTree(&pq);
    char Treefilepath[256];
    sprintf(Treefilepath, PATH, treeFile);

    FILE* output = fopen(Treefilepath, "w");
    if (!output) {
        perror("无法打开赫夫曼树文件");
        exit(1);
    }

    saveHuffmanTree(root, output);
    fclose(output);
}

// 编码函数
void Encode(const char* treeFile, const char* inputFile, const char* outputFile) {

    // 构造文件的完整路径
    char filepath[256];
    sprintf(filepath, PATH, treeFile);

    FILE* tree = fopen(filepath, "r");
    if (!tree) {
        perror("无法打开赫夫曼树文件");
        exit(1);
    }

    Node* root = loadHuffmanTree(tree);
    fclose(tree);

    char codes[MAX_NODES][MAX_CODE_LEN] = { {0} };
    char code[MAX_CODE_LEN];
    generateCodes(root, code, 0, codes);

    char infilepath[256];
    sprintf(infilepath, PATH, inputFile);

    FILE* input = fopen(infilepath, "r");
    if (!input) {
        perror("无法打开待编码文件");
        exit(1);
    }

    char outfilepath[256];
    sprintf(outfilepath, PATH, outputFile);

    FILE* output = fopen(outfilepath, "w");
    if (!output) {
        perror("无法打开编码输出文件");
        exit(1);
    }
    printf("编码后为:");
    char line[1024], encoded[1024];
    while (fgets(line, sizeof(line), input)) {
        encodeString(line, codes, encoded);
        fprintf(output, "%s", encoded);
        printf("%s", encoded);
    }
    printf("\n");

    fclose(input);
    fclose(output);
}

// 解码函数
void Decode(const char* treeFile, const char* inputFile, const char* outputFile) {

    // 构造文件的完整路径
    char filepath[256];
    sprintf(filepath, PATH, treeFile);


    FILE* tree = fopen(filepath, "r");
    if (!tree) {
        perror("无法打开赫夫曼树文件");
        exit(1);
    }

    Node* root = loadHuffmanTree(tree);
    fclose(tree);

    char infilepath[256];
    sprintf(infilepath, PATH, inputFile);

    FILE* input = fopen(infilepath, "r");
    if (!input) {
        perror("无法打开编码文件");
        exit(1);
    }

    char outfilepath[256];
    sprintf(outfilepath, PATH, outputFile);

    FILE* output = fopen(outfilepath, "w");
    if (!output) {
        perror("无法打开解码输出文件");
        exit(1);
    }
    printf("译码后为:");
    char encoded[1024], decoded[1024];
    while (fgets(encoded, sizeof(encoded), input)) {
        decodeString(encoded, root, decoded);
        fprintf(output, "%s", decoded);
        printf("%s", decoded);
    }
    printf("\n");

    fclose(input);
    fclose(output);
}


// 初始化优先级队列
void initQueue(PriorityQueue* pq) {
    pq->size = 0;
}

// 向优先级队列插入节点
void enqueue(PriorityQueue* pq, Node* node) {
    pq->data[pq->size++] = node; // 向队列最后插入节点
    int i = pq->size - 1; // 获取最后一个节点的索引
    while (i > 0 && (pq->data[i]->freq < pq->data[(i - 1) / 2]->freq || (pq->data[i]->freq == pq->data[(i - 1) / 2]->freq && pq->data[i] < pq->data[(i - 1) / 2]))) {
        Node* temp = pq->data[i];
        pq->data[i] = pq->data[(i - 1) / 2];
        pq->data[(i - 1) / 2] = temp;
        i = (i - 1) / 2;
    }
}

// 从优先级队列中取出最小节点
Node* dequeue(PriorityQueue* pq) {
    Node* minNode = pq->data[0];
    pq->data[0] = pq->data[--pq->size];
    int i = 0;
    while (1) {
        int smallest = i;
        int left = 2 * i + 1;
        int right = 2 * i + 2;
        if (left < pq->size && (pq->data[left]->freq < pq->data[smallest]->freq ||
            (pq->data[left]->freq == pq->data[smallest]->freq &&
                pq->data[left] < pq->data[smallest]))) {
            smallest = left;
        }
        if (right < pq->size && (pq->data[right]->freq < pq->data[smallest]->freq ||
            (pq->data[right]->freq == pq->data[smallest]->freq &&
                pq->data[right] < pq->data[smallest]))) {
            smallest = right;
        }
        if (smallest == i) break;
        Node* temp = pq->data[i];
        pq->data[i] = pq->data[smallest];
        pq->data[smallest] = temp;
        i = smallest;
    }
    return minNode;
}

// 构造霍夫曼树
Node* buildHuffmanTree(PriorityQueue* pq) {
    while (pq->size > 1) {
        Node* left = dequeue(pq);
        Node* right = dequeue(pq);

        Node* parent = createNode('\0', left->freq + right->freq);
        parent->left = left;
        parent->right = right;

        enqueue(pq, parent);
    }
    return dequeue(pq);
}

// 生成霍夫曼编码
void generateCodes(Node* root, char* code, int depth, char codes[MAX_NODES][MAX_CODE_LEN]) {
    if (!root) return;

    // 叶子节点
    if (!root->left && !root->right) {
        code[depth] = '\0';
        strcpy(codes[(int)root->ch], code);
        printf("字符%c的编码为%s\n", root->ch, code);
        return;
    }

    // 左分支
    code[depth] = '0';
    generateCodes(root->left, code, depth + 1, codes);

    // 右分支
    code[depth] = '1';
    generateCodes(root->right, code, depth + 1, codes);
}

// 对字符串进行编码
void encodeString(const char* str, char codes[MAX_NODES][MAX_CODE_LEN], char* encoded) {
    encoded[0] = '\0';
    for (int i = 0; str[i]; i++) {
        strcat(encoded, codes[(int)str[i]]);
        if (codes[(int)str[i]][0] == '\0') printf("不存在字符");
    }
}

// 对二进制字符串进行解码
void decodeString(const char* encoded, Node* root, char* decoded) {
    Node* current = root;
    int i = 0, j = 0;
    while (encoded[i]) {
        current = (encoded[i] == '0') ? current->left : current->right;
        i++;
        if (!current->left && !current->right) {
            decoded[j++] = current->ch;
            current = root;
        }
    }
    decoded[j] = '\0';
}

// 工具函数：保存赫夫曼树到文件
void saveHuffmanTree(Node* root, FILE* file) {
    if (!root) {
        //fputc('#', file);
        fprintf(file, "#");
        //fflush(file);
        return;
    }
    if (root->ch != '\0') {
        fputc(root->ch, file);
        //fprintf(file, "%c",root->ch);
        //fprintf(file, "????");
        //fflush(file);
    }
    else {
        fprintf(file, "\n");
    }

    saveHuffmanTree(root->left, file);
    saveHuffmanTree(root->right, file);
}

// 工具函数：从文件加载赫夫曼树
Node* loadHuffmanTree(FILE* file) {
    char ch = fgetc(file);
    if (ch == '#') return NULL;
    Node* node = createNode(ch, 0);
    node->left = loadHuffmanTree(file);
    node->right = loadHuffmanTree(file);
    return node;
}

void test() {
    int n;
    scanf("%d", &n);

    PriorityQueue pq;
    initQueue(&pq);

    char inputLine[128];
    char ch;
    int freq;

    // 输入字符及其频率
    char* inputChars = new char[n]; // 用来保存输入的字符顺序
    for (int i = 0; i < n; i++) {
        scanf(" %[^\n]", inputLine); // 逐行读取
        sscanf(inputLine, "%c:%d", &ch, &freq); // 解析字符和频率

        // 处理字符为“空格”时的特殊情况
        if (ch == ':') {
            ch = ' '; // 将空格字符作为特殊符号处理
            sscanf(inputLine, ":%d", &freq);
        }

        inputChars[i] = ch;  // 保存字符顺序
        enqueue(&pq, createNode(ch, freq));
    }

    // 构造霍夫曼树
    Node* root = buildHuffmanTree(&pq);

    // 生成霍夫曼编码
    char codes[MAX_NODES][MAX_CODE_LEN] = { {0} };
    char code[MAX_CODE_LEN];
    generateCodes(root, code, 0, codes);

    // 输出霍夫曼编码，按照输入顺序
    printf("霍夫曼的字符编码:\n");
    for (int i = 0; i < n; i++) {
        char ch = inputChars[i]; // 使用输入顺序的字符
        printf("%c:%s\n", ch, codes[(int)ch]);
    }

    printf("\n");

    // 输入待编码的字符串
    char input[1024], encoded[1024];
    int i = 0;
    getchar();  // 消耗掉输入前的换行符
    fgets(input, sizeof(input), stdin); // 使用fgets代替scanf，能够处理空格和特殊字符
    encodeString(input, codes, encoded);
    while (1) {
        if (input[i] == '\n') {
            input[i] = '\0';
            break;
        }
        i++;
    }
    printf("%s编码后:\n%s\n", input, encoded);

    printf("\n");

    // 输入二进制编码的字符串
    char binary[1024], decoded[1024];
    scanf(" %s", binary);
    decodeString(binary, root, decoded);
    printf("%s解码后:\n%s\n", binary, decoded);

}

// 辅助函数：递归打印赫夫曼树
void printHuffmanTreeHelper(Node* root, int depth, int isLastChild, int* hasSibling) {
    if (!root) return;

    // 打印缩进
    for (int i = 0; i < depth; i++) {
        if (i == depth - 1) {
            // 对最后一个孩子节点使用 └──
            printf(isLastChild ? "    └── " : "    ├── ");
        }
        else {
            // 对于非最后一个子节点，使用竖线 │
            printf(hasSibling[i] ? "    │   " : "        ");
        }
    }

    // 打印当前节点
    if (root->ch == '\0') {
        printf("(%d)\n", root->freq); // 非叶子节点
    }
    else {
        if (root->ch == '\n') {
            printf("(%d) '\\n'\n", root->freq); // 换行符特殊显示
        }
        else if (root->ch == ' ') {
            printf("(%d) 'SPACE'\n", root->freq); // 空格符特殊显示
        }
        else {
            printf("(%d) '%c'\n", root->freq, root->ch); // 叶子节点
        }
    }

    // 更新子节点是否有兄弟节点
    if (root->left || root->right) {
        hasSibling[depth] = !isLastChild;  // 更新是否有兄弟节点
        if (root->left) {
            printHuffmanTreeHelper(root->left, depth + 1, root->right == NULL, hasSibling);
        }
        if (root->right) {
            printHuffmanTreeHelper(root->right, depth + 1, 1, hasSibling);
        }
    }
}

// 打印赫夫曼树（主函数接口）
void printHuffmanTree(Node* root) {
    if (!root) {
        printf("空树\n");
        return;
    }
    printf("赫夫曼树结构:\n");

    int hasSibling[100] = { 0 }; // 记录每层是否存在兄弟节点
    printHuffmanTreeHelper(root, 0, 1, hasSibling);
}

void CreateBlankFrequencyFile(const char* filename) {
    char filepath[256];
    sprintf(filepath, PATH, filename); // 修改为具体路径
    FILE* file = fopen(filepath, "w");
    if (!file) {
        perror("无法创建文件");
        exit(EXIT_FAILURE);
    }

    fprintf(file, "a:5\n");
    fprintf(file, "b:9\n");
    fprintf(file, "c:12\n");
    fprintf(file, "d:13\n");
    fprintf(file, "e:16\n");
    fprintf(file, "f:45\n");

    fclose(file);

    printf("空白字符频率文件已创建: %s\n", filepath);
}

int main() {
    int choice;

    while (1) {

        printf("\n\n");
        printf("请选择操作：\n");
        printf("1. 初始化赫夫曼树\n");
        printf("2. 编码文本\n");
        printf("3. 解码文本\n");
        printf("4. 测试程序\n");
        printf("5. 创建空白频率文件\n");
        printf("6. 打印赫夫曼树\n");
        printf("0. 退出\n");

        printf("\n请输入选项 (0-6): ");
        if (scanf("%d", &choice) != 1) break;

        if (choice == 0) {
            printf("程序退出。\n");
            break;
        }

        char freqFile[256], treeFile[256], inputFile[256], outputFile[256];

        switch (choice) {
        case 1:
            printf("请输入字符频率文件路径 (例如: charFrequency): ");
            scanf("%248s", freqFile);
            printf("请输入保存赫夫曼树文件路径 (例如: hfmTree): ");
            scanf("%248s", treeFile);
            Init(freqFile, treeFile);
            printf("赫夫曼树已生成并存储至文件 %s。\n", treeFile);
            break;

        case 2:
            printf("请输入赫夫曼树文件路径 (例如: hfmTree): ");
            scanf("%248s", treeFile);
            printf("请输入待编码文件路径 (例如: ToBeTran): ");
            scanf("%248s", inputFile);
            printf("请输入保存编码结果文件路径 (例如: CodeFile): ");
            scanf("%248s", outputFile);
            Encode(treeFile, inputFile, outputFile);
            printf("编码完成，结果已保存至文件 %s。\n", outputFile);
            break;

        case 3:
            printf("请输入赫夫曼树文件路径 (例如: hfmTree): ");
            scanf("%248s", treeFile);
            printf("请输入编码文件路径 (例如: CodeFile): ");
            scanf("%248s", inputFile);
            printf("请输入保存解码结果文件路径 (例如: TextFile): ");
            scanf("%248s", outputFile);
            Decode(treeFile, inputFile, outputFile);
            printf("解码完成，结果已保存至文件 %s。\n", outputFile);
            break;

        case 4:
            test();
            break;

        case 5:
            char filename[256];
            printf("请输入要创建的字符频率文件名: ");
            scanf("%248s", filename);

            CreateBlankFrequencyFile(filename);
            break;

        case 6: {
            printf("请输入频率文件路径:");
            scanf("%248s", freqFile);
            // 构造文件的完整路径
            char filepath[256];
            sprintf(filepath, PATH, freqFile);

            FILE* input = fopen(filepath, "r");
            if (!input) {
                perror("无法打开字符频率文件");
                exit(1);
            }

            PriorityQueue pq;
            initQueue(&pq);

            char line[128];
            char ch;
            int freq;
            while (fgets(line, sizeof(line), input)) {
                sscanf(line, "%c:%d", &ch, &freq);
                enqueue(&pq, createNode(ch, freq));
            }
            fclose(input);
            Node* root = buildHuffmanTree(&pq);

            printHuffmanTree(root);
            break;
        }
        default:
            printf("无效选项，请重新输入。\n");
            break;
        }
    }

    return 0;
}
