#include "search.h"
#include "ui_search.h"
#include <QMessageBox>
#include <QSqlQuery>
#include <QSqlTableModel>
#include <internal.h>

Search::Search(QWidget *parent)
    : QWidget(parent)
    , ui(new Ui::Search)
{
    ui->setupUi(this);
    this->setWindowTitle("查询界面");


    QSqlTableModel  *model=new QSqlTableModel;
    model->setTable("reservation");
    model->select();
    ui->tableView->setModel(model);
}

Search::~Search()
{
    delete ui;
}

void Search::on_pushButton_2_clicked()
{
    this->close();
    internal *intern=new internal;
    intern->show();
}




void Search::on_pushButton_clicked()
{

}


void Search::on_SearchButton_clicked()
{
    QString tele = ui->TelephoneEdit->text();
    QSqlTableModel  *model=new QSqlTableModel;
    model->setTable("reservation");
    model->setFilter(QString("telephone = '%1'").arg(tele));
    model->select();
    ui->tableView->setModel(model);
}
