#include "reservation.h"
#include "ui_reservation.h"
#include <internal.h>
#include <QMessageBox>
#include <QSqlQuery>
#include <QSqlTableModel>

Reservation::Reservation(QWidget *parent)
    : QWidget(parent)
    , ui(new Ui::Reservation)
{
    ui->setupUi(this);
    this->setWindowTitle("预订界面");
}

Reservation::~Reservation()
{
    delete ui;
}

void Reservation::on_BackButton_clicked()
{
    this->close();
    internal *inter=new internal;
    inter->show();
}


void Reservation::on_SubmitButton_clicked()
{
    QString Name=ui->NameEdit->text();
    QString Tele=ui->TeleEdit->text();
    QString Time=ui->TimeEdit->text();
    QString cmd=QString("insert into reservation values('%1','%2','%3')").arg(Name).arg(Tele).arg(Time);
    QSqlQuery query;
    query.exec(cmd);
    QMessageBox::information(this,"预约提示","成功预约！");
}
