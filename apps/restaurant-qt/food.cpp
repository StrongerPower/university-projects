#include "food.h"
#include "ui_food.h"
#include <internal.h>
#include <QMessageBox>
#include <QSqlQuery>
#include <QSqlTableModel>
#include <QVariant>
#include <pay.h>


int Food::sum=0;
Food::Food(QWidget *parent)
    : QWidget(parent)
    , ui(new Ui::Food)
    , flag(0)
{

    ui->setupUi(this);

    ui->Food_comboBox->clear();
    query.prepare("select distinct name from foodlist");//获取年级，不重复
    query.exec();//运行数据库
    while(query.next())
    {
        QString grade = query.value(0).toString();
        ui->Food_comboBox->addItem(grade);
    }


}

Food::~Food()
{
    delete ui;
}

void Food::on_Tele_Button_clicked()
{
    QString tele=ui->TelephoneEdit->text();
    QSqlTableModel *m=new QSqlTableModel(this);
    m->setTable("reservation");
    m->setSort(0, Qt::AscendingOrder);
    m->setEditStrategy(QSqlTableModel::OnFieldChange);
    m->setFilter(QString("telephone = '%1'").arg(tele));
    m->select();
    int row=m->rowCount();
    if(row==0){
        QMessageBox::information(this,"提示","未找到该预约信息！");
        flag=0;
    }else
    {
        QMessageBox::information(this,"提示","成功绑定手机号！");
        flag=1;
        QSqlTableModel *m1=new QSqlTableModel(this);
        m1->setTable("food");
        m1->setSort(0, Qt::AscendingOrder);
        m1->setEditStrategy(QSqlTableModel::OnFieldChange);
        m1->setFilter(QString("telephone = '%1'").arg(tele));
        m1->select();
        sum=0;

        for(int r=0;r<m1->rowCount();++r)
        {
            QModelIndex in1=m1->index(r,1);
            QModelIndex in2=m1->index(r,2);
            QVariant V1=m1->data(in1);
            QVariant V2=m1->data(in2);
            sum+=V1.toInt()*V2.toInt();
        }

        QString tmp=QString("%1").arg(sum);
        ui->Sum_Label->setText(tmp);
        ui->Food_tableView->setModel(m1);
    }
}


void Food::on_Submit_button_clicked()
{
    if(flag){

        query.prepare("SELECT price FROM foodlist WHERE name = :nameV");//获取年级，不重复
        query.bindValue(":nameV",ui->Food_comboBox->currentText());
        query.exec();//运行数据库
        query.next();
        QSqlTableModel *m1=new QSqlTableModel(this,db);
        m1->setTable("food");
        m1->setSort(2, Qt::AscendingOrder);
        m1->setEditStrategy(QSqlTableModel::OnFieldChange);
        m1->select();
        m1->insertRow(0);
        m1->setData(m1->index(0, 0), ui->Food_comboBox->currentText());
        m1->setData(m1->index(0, 1), query.value(0).toString());
        m1->setData(m1->index(0, 2), ui->Number_spinBox->text());
        m1->setData(m1->index(0, 3), ui->TelephoneEdit->text());
        //m1->setFilter(QString("telephone = '%1'").arg(tele));
        sum=0;
        for(int r=0;r<m1->rowCount();++r)
        {
            QModelIndex in1=m1->index(r,1);
            QModelIndex in2=m1->index(r,2);
            QVariant V1=m1->data(in1);
            QVariant V2=m1->data(in2);
            sum+=V1.toInt()*V2.toInt();
        }

        QString tmp=QString("%1").arg(sum);
        ui->Sum_Label->setText(tmp);
        ui->Food_tableView->setModel(m1);

    }else
    {
        QMessageBox::information(this,"提示","未绑定手机号码！");
    }
}


void Food::on_OK_Button_clicked()
{
    this->hide();
    internal *inn=new internal;
    inn->show();
}


void Food::on_PayButton_clicked()
{
    pay *p=new pay;
    p->show();
}


void Food::on_PayButton_clicked(bool checked)
{

}
