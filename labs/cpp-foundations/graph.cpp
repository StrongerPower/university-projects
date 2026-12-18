#include <stdio.h>
#include <stdlib.h>

#define MAX_VERTICES 100

// 定义邻接表的节点结构
typedef struct Node {
    int vertex;            // 目标顶点
    struct Node* next;     // 指向下一个节点
} Node;

// 定义邻接表的头节点结构
typedef struct {
    int vertex;            // 顶点信息
    Node* head;            // 指向邻接链表的头指针
} AdjList;

// 图的结构体
typedef struct {
    int numVertices;       // 顶点数量
    int numEdges;          // 边的数量
    AdjList adjList[MAX_VERTICES + 1]; // 邻接表数组（从1开始）
    int isDirected;        // 图的类型（0: 无向图, 1: 有向图）
} Graph;

// 初始化图
void initializeGraph(Graph* graph, int vertices, int edges, int isDirected) {
    graph->numVertices = vertices;
    graph->numEdges = edges;
    graph->isDirected = isDirected;

    for (int i = 1; i <= vertices; i++) { // 从1开始初始化
        graph->adjList[i].vertex = i;
        graph->adjList[i].head = NULL;
    }
}

// 添加边
void addEdge(Graph* graph, int src, int dest) {
    // 添加 src -> dest
    Node* newNode = (Node*)malloc(sizeof(Node));
    newNode->vertex = dest;
    newNode->next = graph->adjList[src].head;
    graph->adjList[src].head = newNode;

    // 如果是无向图，添加 dest -> src
    if (!graph->isDirected) {
        newNode = (Node*)malloc(sizeof(Node));
        newNode->vertex = src;
        newNode->next = graph->adjList[dest].head;
        graph->adjList[dest].head = newNode;
    }
}

// 输出邻接表
void printGraph(Graph* graph) {
    for (int i = 1; i <= graph->numVertices; i++) { // 从1开始输出
        Node* temp = graph->adjList[i].head;
        printf("顶点 %d: ", graph->adjList[i].vertex);
        while (temp) {
            printf("-> 顶点 %d ", temp->vertex);
            temp = temp->next;
        }
        printf("-> NULL\n");
    }
}

// 计算顶点的度数
int calculateDegree(Graph* graph, int vertex) {
    int degree = 0;
    Node* temp = graph->adjList[vertex].head;
    while (temp) {
        degree++;
        temp = temp->next;
    }
    return degree;
}

// 判断两个顶点之间是否存在边
int hasEdge(Graph* graph, int src, int dest) {
    Node* temp = graph->adjList[src].head;
    while (temp) {
        if (temp->vertex == dest) {
            return 1; // 存在边
        }
        temp = temp->next;
    }
    return 0; // 不存在边
}

int main() {
    Graph graph;
    int vertices, edges, graphType;

    // 输入图的类型
    printf("请输入图的类型（0: 无向图, 1: 有向图）: ");
    scanf("%d", &graphType);

    // 输入顶点数和边数
    printf("请输入顶点数和边数: ");
    scanf("%d %d", &vertices, &edges);

    initializeGraph(&graph, vertices, edges, graphType);

    // 输入边的信息
    printf("请输入边的信息（格式：顶点1 顶点2）:\n");
    for (int i = 0; i < edges; i++) {
        int src, dest;
        scanf("%d %d", &src, &dest);
        addEdge(&graph, src, dest);
    }

    // 输出邻接表
    printf("\n构造的邻接表:\n");
    printGraph(&graph);

    // 计算顶点的度数
    int vertex;
    printf("\n请输入要计算度数的顶点: ");
    scanf("%d", &vertex);
    printf("顶点 %d 的度数为: %d\n", vertex, calculateDegree(&graph, vertex));

    // 判断两个顶点之间是否有边
    int src, dest;
    printf("\n请输入两个顶点，判断它们是否有边相连（格式：顶点1 顶点2）: ");
    scanf("%d %d", &src, &dest);
    if (hasEdge(&graph, src, dest)) {
        printf("顶点 %d 和顶点 %d 之间存在边。\n", src, dest);
    } else {
        printf("顶点 %d 和顶点 %d 之间不存在边。\n", src, dest);
    }

    return 0;
}
