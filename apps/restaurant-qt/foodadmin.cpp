#include "foodadmin.h"
#include "ui_foodadmin.h"
#include <QMessageBox>
#include <QSqlQuery>
#include <QSqlTableModel>

FoodAdmin::FoodAdmin(QWidget *parent)
    : QWidget(parent)
    , ui(new Ui::FoodAdmin)
{
    ui->setupUi(this);
    QSqlTableModel *m1=new QSqlTableModel(this);
    m1->setTable("foodlist");
    m1->setSort(0, Qt::AscendingOrder);
    m1->setEditStrategy(QSqlTableModel::OnFieldChange);
    m1->select();
    ui->m1_Table->setModel(m1);

    QSqlTableModel *m2=new QSqlTableModel(this);
    m2->setTable("food");
    m2->setSort(0, Qt::AscendingOrder);
    m2->setEditStrategy(QSqlTableModel::OnFieldChange);
    m2->select();
    ui->m2_Table->setModel(m2);
}

FoodAdmin::~FoodAdmin()
{
    delete ui;
}

void FoodAdmin::on_Search_Button_clicked()
{
    QString tele=ui->Tele_Edit->text();
    QSqlTableModel *m2=new QSqlTableModel(this);
    m2->setTable("food");
    m2->setSort(0, Qt::AscendingOrder);
    m2->setEditStrategy(QSqlTableModel::OnFieldChange);
    m2->setFilter(QString("telephone = '%1'").arg(tele));
    m2->select();
    ui->m2_Table->setModel(m2);
}


void FoodAdmin::on_m1_Table_clicked(const QModelIndex &index)
{
    m1_lastClickRow = index.row();
}


void FoodAdmin::on_m2_Table_clicked(const QModelIndex &index)
{
    m2_lastClickRow = index.row();
}


void FoodAdmin::on_m1_add_Button_clicked()
{
    QSqlTableModel *m1=new QSqlTableModel(this);
    m1->setTable("foodlist");
    m1->setSort(0, Qt::AscendingOrder);
    m1->setEditStrategy(QSqlTableModel::OnFieldChange);
    m1->select();
    ui->m1_Table->setModel(m1);
    m1->insertRow(m1_lastClickRow);
    m1->setData(m1->index(m1_lastClickRow, 0), ui->Food_Edit->text());
    m1->setData(m1->index(m1_lastClickRow, 1), ui->Price_Edit->text());
}




void FoodAdmin::on_m2_delete_Button_clicked()
{
    QSqlTableModel *m2=new QSqlTableModel(this);
    m2->setTable("food");
    m2->setSort(2, Qt::AscendingOrder);
    m2->setEditStrategy(QSqlTableModel::OnFieldChange);
    m2->select();
    ui->m2_Table->setModel(m2);
    if(m2->rowCount() == 0)
        return;
    m2->removeRow(m2_lastClickRow);
    m2_lastClickRow = 0;
}


void FoodAdmin::on_m1_delete_Button_clicked()
{
    QSqlTableModel *m1=new QSqlTableModel(this);
    m1->setTable("foodlist");
    m1->setSort(0, Qt::AscendingOrder);
    m1->setEditStrategy(QSqlTableModel::OnFieldChange);
    m1->select();
    ui->m1_Table->setModel(m1);
    if(m1->rowCount() == 0)
        return;
    m1->removeRow(m1_lastClickRow);
    m1_lastClickRow = 0;
}


void FoodAdmin::on_Back_Button_clicked()
{
    this->close();
}
