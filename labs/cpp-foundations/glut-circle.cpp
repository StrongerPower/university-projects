//
//  main.cpp
//  实验一
//
//
#define GL_SILENCE_DEPRECATION
#include <iostream>
#include <math.h>
#include <GLUT/glut.h>
using namespace std;
void D_circle(void);
void D_ju(void);

class point{
public:
    void set_point(int a,int b){
        this->x=a;
        this->y=b;
    }
    int get_x(){
        return x;
    }
    int get_y(){
        return y;
    }
    void print_point(){
        cout<<"x="<<x<<",y="<<y;
    }
private:
    int x=0;
    int y=0;
};

class color{
public:
    void set_color(int a,int b,int c){
        if(0<=a&&a<=256&&0<=b&&b<=256&&0<=c&&c<=256){
            this->R=a;
            this->G=b;
            this->B=c;
        }else{
            cout<<"The color is wrong!"<<endl;
        }
    }
    int get_R(){
        return R;
    }
    int get_G(){
        return G;
    }
    int get_B(){
        return B;
    }
private:
    int R;
    int G;
    int B;
};

class circle{
public:
    void set_point(int a,int b){
        this->X.set_point(a,b);
    }
    void set_r(int a){
        this->r=a;
    }
    void set_c(int a,int b,int c){
        this->C.set_color(a,b,c);
    }
    point get_point(){
        return X;
    }
    color get_color(){
        return C;
    }
    int get_r(){
        return r;
    }

    void Draw_circle(void){
        glutDisplayFunc(&D_circle);
    }
private:
    point X;
    int r=1;
    color C;
};

class ju{
public:
    void set_point(int a,int b){
        this->X.set_point(a, b);
    }
    void set_size(int a,int b){
        this->a=a;
        this->b=b;
    }
    void set_color(int a,int b,int c){
        this->C.set_color(a, b, c);
    }
    point get_point(){
        return X;
    }
    color get_color(){
        return C;
    }
    void Draw_ju(void){
        glutDisplayFunc(&D_ju);
    }
    int a,b;
private:
    point X;
    color C;
};
circle A;
ju B;
const int n = 1000;
//const GLfloat R = 0.5f;
const GLfloat Pi = 3.1415926536f;
const GLfloat factor = 0.1f;
float R=1;
float X,Y;
int r,g,b;
void D_circle(void)
{
    //绘制圆
    int i;
    glClear(GL_COLOR_BUFFER_BIT);//清空颜色缓冲池
    glBegin(GL_POLYGON);
    glColor3f(r&0x02, g&0x02, b&0x02);
    for(i=0; i<n; ++i)
        glVertex2f(X+R*cos(2*Pi/n*i), Y+R*sin(2*Pi/n*i));
    glEnd();
    glColor3f((B.get_color().get_R())&0x02, (B.get_color().get_G())&0x02, (B.get_color().get_B())&0x02);    //设置绘图颜色
    glRectf(B.get_point().get_x()-0.5*B.a, B.get_point().get_y()-0.5*B.b, B.get_point().get_x()+0.5*B.a, B.get_point().get_y()+0.5*B.b);  //绘制矩形
    glFlush();
}

void D_ju(void){
//    //绘制矩形
//
//    glColor3f((B.get_color().get_R())&0x02, (B.get_color().get_G())&0x02, (B.get_color().get_B())&0x02);    //设置绘图颜色
//    glRectf(B.get_point().get_x()-0.5*B.a, B.get_point().get_y()-0.5*B.b, B.get_point().get_x()+0.5*B.a, B.get_point().get_y()+0.5*B.b);  //绘制矩形
//    glFlush();  //执行OpenGL指令列表中的指令
//
}

int main(int argc, char *argv[])
{

    int tmp;
    int x1,x2;
    int t1=0,t2=0,t3=0;
    cout<<"请输入圆半径：";
    cin>>tmp;
    cout<<"请输入圆点的坐标：";
    scanf("%d%d",&x1,&x2);
    cout<<"请设置圆颜色（R，G，B）：";
    getchar();
    scanf("%d%d%d",&t1,&t2,&t3);
    int j1,j2,j3,j4,j5,j6,j7;
    cout<<"请输入矩形中心点坐标：";
    scanf("%d%d",&j1,&j2);
    cout<<"请输入矩形长和宽：";
    scanf("%d%d",&j3,&j4);
    cout<<"请设置矩形颜色（R，G，B）：";
    scanf("%d%d%d",&j5,&j6,&j7);
    B.set_point(j1*0.5, j2*0.5);
    B.set_size(j3, j4);
    B.set_color(j5, j6, j7);
    A.set_c(t1,t2,t3);
    A.set_r(tmp);
    A.set_point(x1, x2);
    R=(A.get_r())*0.01;
    X=(A.get_point().get_x())*0.1;
    Y=(A.get_point().get_x())*0.1;
    r=(A.get_color().get_R());
    g=(A.get_color().get_G());
    b=(A.get_color().get_B());
    glutInit(&argc, argv);
    glutInitDisplayMode(GLUT_RGB | GLUT_SINGLE);
    glutInitWindowPosition(100, 100);
    glutInitWindowSize(700, 700);
    glutCreateWindow("OpenGL绘制图形");
    A.Draw_circle();
    glutMainLoop();

    return 0;
}
