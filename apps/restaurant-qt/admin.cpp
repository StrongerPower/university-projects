#include "admin.h"
#include "ui_admin.h"
#include <internal.h>
#include <QMessageBox>
#include <QSqlQuery>
#include <QSqlTableModel>
#include <foodadmin.h>
#include <mainwindow.h>


Admin::Admin(QWidget *parent)
    : QWidget(parent)
    , ui(new Ui::Admin)
    ,m1_lastClickRow(0)
    //,m2_lastClickRow(0)
{
    ui->setupUi(this);
    QSqlTableModel *m1=new QSqlTableModel(this,db);
    m1->setTable("userinfo");
    m1->setSort(0, Qt::AscendingOrder);
    m1->setEditStrategy(QSqlTableModel::OnFieldChange);
    m1->select();
    ui->Login_Table->setModel(m1);

    QSqlTableModel *m2=new QSqlTableModel(this,db);
    m2->setTable("reservation");
    m2->setSort(2, Qt::AscendingOrder);
    m2->setEditStrategy(QSqlTableModel::OnFieldChange);
    m2->select();
    ui->Reservation_Table->setModel(m2);
}

Admin::~Admin()
{
    delete ui;
}

void Admin::on_Back_Button_clicked()
{
    this->close();
    MainWindow *inter= new MainWindow;
    inter->show();
}


void Admin::on_Login_Table_clicked(const QModelIndex &index)
{
    m1_lastClickRow = index.row();
}


void Admin::on_Reservation_Table_clicked(const QModelIndex &index)
{
    m2_lastClickRow = index.row();
}


void Admin::on_Login_Delete_clicked()
{
    QSqlTableModel *m1=new QSqlTableModel(this,db);
    m1->setTable("userinfo");
    m1->setSort(0, Qt::AscendingOrder);
    m1->setEditStrategy(QSqlTableModel::OnFieldChange);
    m1->select();
    ui->Login_Table->setModel(m1);
    if(m1->rowCount() == 0)
        return;
    m1->removeRow(m1_lastClickRow);
    m1_lastClickRow = 0;



    /*
    QString name=ui->NameEdit->text();
    QString cmd=QString("delete from userinfo where username='%1'").arg(name);
    QSqlQuery query;
    query.exec(cmd);
    this->close();
    Admin *ad=new Admin;
    ad->show();
    */
}


void Admin::on_Reservation_Delete_clicked()
{

    QSqlTableModel *m2=new QSqlTableModel(this,db);
    m2->setTable("reservation");
    m2->setSort(2, Qt::AscendingOrder);
    m2->setEditStrategy(QSqlTableModel::OnFieldChange);
    m2->select();
    ui->Reservation_Table->setModel(m2);
    if(m2->rowCount() == 0)
        return;
    m2->removeRow(m2_lastClickRow);
    m2_lastClickRow = 0;



    /*
    QString name=ui->Name2Edit->text();
    QString cmd=QString("delete from reservation where name='%1'").arg(name);
    QSqlQuery query;
    query.exec(cmd);
    this->close();
    Admin *ad=new Admin;
    ad->show();
    */
}


void Admin::on_Login_Add_clicked()
{
    QSqlTableModel *m1=new QSqlTableModel(this,db);
    m1->setTable("userinfo");
    m1->setSort(0, Qt::AscendingOrder);
    m1->setEditStrategy(QSqlTableModel::OnFieldChange);
    m1->select();
    ui->Login_Table->setModel(m1);
    m1->insertRow(m1_lastClickRow);
    m1->setData(m1->index(m1_lastClickRow, 0), ui->NameEdit->text());
    m1->setData(m1->index(m1_lastClickRow, 1), ui->PasswordEdit->text());


    /*
    QString name=ui->NameEdit->text();
    QString Password=ui->PasswordEdit->text();
    QString cmd=QString("insert into userinfo values('%1','%2')").arg(name).arg(Password);
    QSqlQuery query;
    query.exec(cmd);
    this->close();
    Admin *ad=new Admin;
    ad->show();
    */
}


void Admin::on_Reservation_Add_clicked()
{
    QSqlTableModel *m2=new QSqlTableModel(this,db);
    m2->setTable("reservation");
    m2->setSort(2, Qt::AscendingOrder);
    m2->setEditStrategy(QSqlTableModel::OnFieldChange);
    m2->select();
    ui->Reservation_Table->setModel(m2);
    m2->insertRow(m2_lastClickRow);
    m2->setData(m2->index(m2_lastClickRow, 0), ui->Name2Edit->text());
    m2->setData(m2->index(m2_lastClickRow, 1), "请输入");
    m2->setData(m2->index(m2_lastClickRow, 2), "请输入");

    /*
    QString name=ui->Name2Edit->text();
    QString cmd=QString("insert into reservation values('%1','0','0')").arg(name);
    QSqlQuery query;
    query.exec(cmd);
    this->close();
    Admin *ad=new Admin;
    ad->show();
    */
}


void Admin::on_RefreshButton_clicked()
{
    this->close();
    Admin *ad=new Admin;
    ad->show();
}


void Admin::on_pushButton_clicked()
{
    FoodAdmin *fad=new FoodAdmin;
    fad->show();
}
