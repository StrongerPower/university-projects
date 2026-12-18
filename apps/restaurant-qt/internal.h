#ifndef INTERNAL_H
#define INTERNAL_H

#include <QWidget>

namespace Ui {
class internal;
}

class internal : public QWidget
{
    Q_OBJECT

public:
    explicit internal(QWidget *parent = nullptr);
    ~internal();

private slots:
    void on_pushButton_clicked();

    void on_pushButton_2_clicked();

    void on_pushButton_3_clicked();

    void on_pushButton_4_clicked();

private:
    Ui::internal *ui;
};

#endif // INTERNAL_H
