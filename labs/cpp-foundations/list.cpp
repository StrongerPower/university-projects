#include <stdio.h>
#include <stdlib.h>

typedef struct Node {
    int data;
    struct Node* next;
} Node;

Node* cj() {
    Node *head = NULL, *temp = NULL, *newNode = NULL;
    int data;
    char ch;
    printf("输入待逆数据:");
    while (scanf("%d", &data) == 1) {
        newNode = (Node*)malloc(sizeof(Node));
        newNode->data = data;
        newNode->next = NULL;
        if (head == NULL) {
            head = newNode;
        } else {
            temp->next = newNode;
        }
        temp = newNode;
        ch = getchar();
        if (ch == '\n') {
            break;
        }
    }
    return head;
}

void shuchu(Node* head) {
    Node* temp = head;
    while (temp != NULL) {
        printf("%d ", temp->data);
        temp = temp->next;
    }
    printf("\n");
}

Node* reverseList(Node* head) {
    Node *p = NULL, *q = head, *next = NULL;
    while (q != NULL) {
        next = q->next;
        q->next=p;
        p=q;
        q=next;
    }
    return p;
}

void des(Node* head) {
    Node* temp = NULL;
    while (head != NULL) {
        temp = head;
        head = head->next;
        free(temp);
    }
}

int main() {
    Node* head = cj();
    printf("输入数据: ");
    shuchu(head);
    head = reverseList(head);
    printf("输出反转后数据: ");
    shuchu(head);
    des(head);
    return 0;
}
