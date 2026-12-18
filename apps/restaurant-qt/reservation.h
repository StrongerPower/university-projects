#ifndef RESERVATION_H
#define RESERVATION_H

#include <QWidget>

namespace Ui {
class Reservation;
}

class Reservation : public QWidget
{
    Q_OBJECT

public:
    explicit Reservation(QWidget *parent = nullptr);
    ~Reservation();

private slots:
    void on_BackButton_clicked();

    void on_SubmitButton_clicked();

private:
    Ui::Reservation *ui;
};

#endif // RESERVATION_H
