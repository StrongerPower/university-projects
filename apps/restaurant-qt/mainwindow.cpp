#include "mainwindow.h"
#include "ui_mainwindow.h"
#include <QMessageBox>
#include <QSqlQuery>
#include <QSqlTableModel>
#include <internal.h>
#include <admin.h>

MainWindow::MainWindow(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::MainWindow)
{
    ui->setupUi(this);
    this->setWindowTitle("登陆程序");
}

MainWindow::~MainWindow()
{
    delete ui;
}

void MainWindow::on_QuitButton_clicked()
{
    //退出
    this->close();
}


void MainWindow::on_LoginButton_clicked()
{
    //登陆
    QString username=ui->Username->text();
    QString password=ui->Password->text();

    //查询数据库验证
    QSqlTableModel *model=new QSqlTableModel;
    model->setTable("userinfo");
    model->setFilter(QString("username='%1' and password='%2'")
                         .arg(username).arg(password));
    model->select();

    const QString adminPassword = qEnvironmentVariable("RESTAURANT_ADMIN_PASSWORD");
    if(!adminPassword.isEmpty() && username==QString("admin") && password==adminPassword)
    {
        QMessageBox::information(this,"管理员提示","成功登陆管理员账号！");
        Admin *ad=new Admin;
        this->close();
        ad->show();
    }else
    {
        //检测是否查询到数据
        int row=model->rowCount();
        if(row>0)
        {
            QMessageBox::information(this,"登陆提示","成功登陆账号！");
            this->close();
            internal * inter=new internal;
            inter->show();
        }else
        {
            QMessageBox::information(this,"登陆提示","登陆账号失败！");
        }
    }
    //释放指针
    delete model;
}


void MainWindow::on_RegisterButton_clicked()
{
    //注册
    QString username=ui->Username->text();
    QString password=ui->Password->text();
    QString cmd=QString("insert into userinfo values('%1','%2')").arg(username).arg(password);
    QSqlQuery query;
    if(query.exec(cmd))
    {
        QMessageBox::information(this,"注册提示","成功注册账号！");
    }else
    {
        QMessageBox::information(this,"注册提示","注册账号失败！");
    }
}
