#include "mainwindow.h"

#include <QApplication>

#include <QSqlDatabase>
#include <QSqlQuery>
#include <Qdebug>
#include <food.h>
#include <foodadmin.h>

int main(int argc, char *argv[])
{
    QApplication a(argc, argv);
    //创建数据库
    QSqlDatabase db=QSqlDatabase::addDatabase("QSQLITE");
    //设置数据库名
    db.setDatabaseName("Login.db");
    //打开数据库
    if(db.open())
    {
        qDebug()<<"Open Database Success!";
    }else
    {
        qDebug()<<"Open Database Failure!";
    }


    //创建数据库表-存储账号密码
    QString cmd="create table if not exists userinfo (username varchar(64),password varchar(64))";
    QString cmd2="create table if not exists reservation (name varchar(64),telephone varchar(64),time varchar(64))";
    QString cmd3="create table if not exists food (name varchar(64),price varchar(64),number varchar(64),telephone varchar(64))";
    QString cmd4="create table if not exists foodlist (name varchar(64),price varchar(64))";

    //执行sql创建语句
    QSqlQuery query;
    if(query.exec(cmd))
    {
        qDebug()<<"exec success!";
    }else
    {
        qDebug()<<"exec failure!";
    }
    query.exec(cmd2);
    query.exec(cmd3);
    query.exec(cmd4);



    MainWindow w;
    w.show();
    return a.exec();
}
