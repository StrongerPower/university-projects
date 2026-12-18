#include "pay.h"
#include "ui_pay.h"

#include <food.h>
#include <QMessageBox>

pay::pay(QWidget *parent)
    : QWidget(parent)
    , ui(new Ui::pay)
{

    ui->setupUi(this);
    ui->Price->setText(QString::number(Food::sum));
    int temp=Food::sum*0.6;
    ui->Price2->setText(QString::number(temp));
}

pay::~pay()
{
    delete ui;
}

void pay::on_pushButton_clicked()
{
    this->close();
}
