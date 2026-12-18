#ifndef ADMIN_H
#define ADMIN_H

#include <QWidget>
#include <internal.h>
#include <QMessageBox>
#include <QSqlQuery>
#include <QSqlTableModel>

namespace Ui {
class Admin;
}

class Admin : public QWidget
{
    Q_OBJECT

public:
    explicit Admin(QWidget *parent = nullptr);
    ~Admin();

private slots:
    void on_Back_Button_clicked();

    void on_Login_Table_clicked(const QModelIndex &index);

    void on_Reservation_Table_clicked(const QModelIndex &index);

    void on_Login_Delete_clicked();

    void on_Reservation_Delete_clicked();

    void on_Login_Add_clicked();

    void on_Reservation_Add_clicked();

    void on_RefreshButton_clicked();

    void on_pushButton_clicked();

private:
    Ui::Admin *ui;
    QSqlTableModel  *m1;      //数据模型对象
    QSqlTableModel  *m2;

    QSqlDatabase    db;
    int m1_lastClickRow;
    int m2_lastClickRow;
};

#endif // ADMIN_H
