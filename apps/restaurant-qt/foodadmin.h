#ifndef FOODADMIN_H
#define FOODADMIN_H

#include <QWidget>
#include <QMessageBox>
#include <QSqlQuery>
#include <QSqlTableModel>

namespace Ui {
class FoodAdmin;
}

class FoodAdmin : public QWidget
{
    Q_OBJECT

public:
    explicit FoodAdmin(QWidget *parent = nullptr);
    ~FoodAdmin();

private slots:
    void on_Search_Button_clicked();

    void on_m1_Table_clicked(const QModelIndex &index);

    void on_m2_Table_clicked(const QModelIndex &index);

    void on_m1_add_Button_clicked();


    void on_m2_delete_Button_clicked();

    void on_m1_delete_Button_clicked();

    void on_Back_Button_clicked();

private:
    Ui::FoodAdmin *ui;
    int m1_lastClickRow;
    int m2_lastClickRow;
};

#endif // FOODADMIN_H
