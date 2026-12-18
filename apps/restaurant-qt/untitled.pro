QT       += core gui sql

greaterThan(QT_MAJOR_VERSION, 4): QT += widgets

CONFIG += c++17

# You can make your code fail to compile if it uses deprecated APIs.
# In order to do so, uncomment the following line.
#DEFINES += QT_DISABLE_DEPRECATED_BEFORE=0x060000    # disables all the APIs deprecated before Qt 6.0.0

SOURCES += \
    admin.cpp \
    food.cpp \
    foodadmin.cpp \
    internal.cpp \
    main.cpp \
    mainwindow.cpp \
    pay.cpp \
    reservation.cpp \
    search.cpp

HEADERS += \
    admin.h \
    food.h \
    foodadmin.h \
    internal.h \
    mainwindow.h \
    pay.h \
    reservation.h \
    search.h

FORMS += \
    admin.ui \
    food.ui \
    foodadmin.ui \
    internal.ui \
    mainwindow.ui \
    pay.ui \
    reservation.ui \
    search.ui

# Default rules for deployment.
qnx: target.path = /tmp/$${TARGET}/bin
else: unix:!android: target.path = /opt/$${TARGET}/bin
!isEmpty(target.path): INSTALLS += target
