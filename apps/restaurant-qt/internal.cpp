#include "internal.h"
#include "ui_internal.h"
#include <mainwindow.h>
#include <reservation.h>
#include <search.h>
#include <admin.h>
#include <food.h>

internal::internal(QWidget *parent)
    : QWidget(parent)
    , ui(new Ui::internal)
{
    ui->setupUi(this);
    this->setWindowTitle("菜单栏");
}

internal::~internal()
{
    delete ui;
}

void internal::on_pushButton_clicked()
{
    this->close();
    MainWindow *w=new MainWindow;
    w->show();
}


void internal::on_pushButton_2_clicked()
{
    this->close();
    Reservation *Reser=new Reservation;
    Reser->show();
}


void internal::on_pushButton_3_clicked()
{
    this->close();
    Search *sear=new Search;
    sear->show();
}


void internal::on_pushButton_4_clicked()
{
    this->hide();
    Food *foo=new Food;
    foo->show();
}
