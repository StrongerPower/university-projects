#define GL_SILENCE_DEPRECATION
#include <iostream>
#include <GLUT/glut.h>

// 假设 Color 是一个表示颜色的类
class Color {
public:
    Color(float r, float g, float b) : red(r), green(g), blue(b) {}
    float red, green, blue;
};

// 抽象图形类

class AbstractShape {
public:
    // 纯虚函数draw
    virtual void draw() const = 0;
    // 静态成员变量，用于计算存活对象数
    static int count;
    // 构造函数
    AbstractShape() {
        count++;
    }
    // 复制构造函数
    AbstractShape(const AbstractShape& other) {
        count++;
    }
    // 析构函数
    virtual ~AbstractShape() {
        count--;
    }

    // 获取存活对象数的静态函数
    static int getCount() {
        return count;
    }
protected:
    Color* color;
};
int AbstractShape::count=0;
// 圆形类
class Circle : public AbstractShape {
public:
    Circle(float radius, const Color& col) : radius(radius) {
        color = new Color(col);
    }
    ~Circle() {
        delete color;
    }
    void draw() const override;
private:
    float radius;
};

// 绘制圆形
void Circle::draw() const {
    glColor3f(color->red, color->green, color->blue);
    glBegin(GL_POLYGON);
    for (int i = 0; i < 360; ++i) {
        float angle = i * 3.14159 / 180;
        glVertex2f(radius * cos(angle), radius * sin(angle));
    }
    glEnd();
}

// 矩形类
class Rectangle : public AbstractShape {
public:
    Rectangle(float width, float height, const Color& col) : width(width), height(height) {
        color = new Color(col);
    }
    ~Rectangle() {
        delete color;
    }
    void draw() const override;
private:
    float width, height;
};

// 绘制矩形
void Rectangle::draw() const {
    glColor3f(color->red, color->green, color->blue);
    glBegin(GL_POLYGON);
    glVertex2f(-width / 2, -height / 2);
    glVertex2f(width / 2, -height / 2);
    glVertex2f(width / 2, height / 2);
    glVertex2f(-width / 2, height / 2);
    glEnd();
}

// 绘制函数
void display() {
    glClear(GL_COLOR_BUFFER_BIT);

    // 创建红色圆形
    Color red(1.0f, 0.0f, 0.0f);
    Circle circle(0.5f, red);
    circle.draw();

    // 创建蓝色矩形
    Color blue(0.0f, 0.0f, 1.0f);
    Rectangle rectangle(1.0f, 0.5f, blue);
    rectangle.draw();
    std::cout << "存活对象数：" << AbstractShape::getCount() << std::endl;
    glFlush();
}

// 初始化OpenGL
void init() {
    glClearColor(1.0f, 1.0f, 1.0f, 1.0f); // 设置背景色为白色
    glMatrixMode(GL_PROJECTION);
    glLoadIdentity();
    gluOrtho2D(-2.0, 2.0, -2.0, 2.0); // 设置坐标系统
}

// 主函数
int main(int argc, char** argv) {
    glutInit(&argc, argv);
    glutInitDisplayMode(GLUT_SINGLE | GLUT_RGB);
    glutInitWindowSize(400, 400);
    glutInitWindowPosition(100, 100);
    glutCreateWindow("OpenGL Shapes");
    init();
    glutDisplayFunc(display);
    glutMainLoop();

    return 0;
}
