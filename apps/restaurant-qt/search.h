#ifndef SEARCH_H
#define SEARCH_H

#include <QWidget>
#include <QSqlTableModel>

namespace Ui {
class Search;
}

class Search : public QWidget
{
    Q_OBJECT

public:
    explicit Search(QWidget *parent = nullptr);
    ~Search();

private slots:
    void on_pushButton_2_clicked();


    void on_pushButton_clicked();

    void on_SearchButton_clicked();

private:
    Ui::Search *ui;

    QSqlTableModel *model;
};

#endif // SEARCH_H
