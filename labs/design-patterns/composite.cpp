#include <iostream>
#include <vector>
#include <string>
using namespace std;
// ===== 抽象组件 =====
class FileComponent {
public:
    virtual void display(int level = 0) = 0;
    virtual ~FileComponent() {}
};
// ===== 叶子节点：文件 =====
class File : public FileComponent {
private:
    string name;
public:
    File(string name) {
        this->name = name;
    }
    void display(int level = 0) override {
        for (int i = 0; i < level; i++) cout << "  ";
        cout << "- 文件：" << name << endl;
    }
};
// ===== 容器节点：文件夹 =====
class Directory : public FileComponent {
private:
    string name;
    vector<FileComponent*> children;
public:
    Directory(string name) {
        this->name = name;
    }
    void add(FileComponent* component) {
        children.push_back(component);
    }
    void display(int level = 0) override {
        for (int i = 0; i < level; i++) cout << "  ";
        cout << "+ 文件夹：" << name << endl;
        for (auto child : children) {
            child->display(level + 1);
        }
    }
};
// ===== 客户端测试 =====
int main() {
    Directory* root = new Directory("根目录");
    Directory* docs = new Directory("文档");
    Directory* images = new Directory("图片");
    File* file1 = new File("作业.docx");
    File* file2 = new File("照片.jpg");
    File* file3 = new File("简历.pdf");
    docs->add(file1);
    docs->add(file3);
    images->add(file2);
    root->add(docs);
    root->add(images);
    // 统一显示
    root->display();
    return 0;
}
