#ifndef FOOD_H
#define FOOD_H

#include <QWidget>
#include <internal.h>
#include <QMessageBox>
#include <QSqlQuery>
#include <QSqlTableModel>


namespace Ui {
class Food;
}

class Food : public QWidget
{
    Q_OBJECT


public:
    explicit Food(QWidget *parent = nullptr);
    ~Food();
    static int sum;


private slots:
    void on_Tele_Button_clicked();

    void on_Submit_button_clicked();

    void on_OK_Button_clicked();

    void on_PayButton_clicked();

    void on_PayButton_clicked(bool checked);

private:
    Ui::Food *ui;
    QSqlTableModel m1;
    QSqlDatabase db;
    QSqlQuery query;
    int tele;
    int flag;

};

#endif // FOOD_H
