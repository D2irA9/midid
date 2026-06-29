from module1 import mod1
from module2 import decrypt_and_show
from module3 import backup_database, restore_database
from module4 import mod4
from module5 import mod5
from module6 import mod6
from module7 import run_gui
from module8 import open_readme
from config import DB_CONFIG

print("=" * 35)

print("\n\tДЕМОНСТРАЦИОННОГО ЭКЗАМЕНА")
print("\t\t\tВариант - 2\n\t\t\tПК - 3\n")

is_main = True
is_module3 = False

while is_main:
    val = int(input("="*35+"\n"
                    "::  1 \tМодуль 1 и 2, Создание пользователь с шифровкой паролей\n"
                    "::  2 \tМодуль 2, Рассшифровка\n"
                    "::  3 \tМодуль 3, Скрипт и файл бэкапа\n"
                    "::  4 \tМодуль 4, Проектирование и реализация базы данных\n"
                    "::  5 \tМодуль 5, Создание процедуры и триггера \n"
                    "::  6 \tМодуль 6, Написание запросов к базе данных\n"
                    "::  7 \tМодуль 7, Разработка модулей программного обеспечения\n"
                    "::  8 \tМодуль 8,  Разработка руководства пользователя\n"
                    "::  0 \tВыход\n"
                    "Введите цисло: "))

    match val:
        case 0:
            print("Пока :)")
            is_main = False

        case 1:
            mod1()

        case 2:
            decrypt_and_show(DB_CONFIG)

        case 3:
            is_module3 = True
            while is_module3:
                val_mod3 = input("\t::  a\tСоздать резервную копию BsALL\n"
                                 "\t::  b\tВосстановить BsAll из бэкапа\n"
                                 "\t::  r\tВернуться\n"
                                 "\tВведите пункт: ")
                match val_mod3:
                    case 'r':
                        print("\tВозращяемся")
                        is_module3 = False

                    case 'a':
                        backup_database('BsAll')

                    case 'b':
                        backup_file = input("Укажите полный путь к файлу бэкапа (например, backups/BsAll_20250629_143022.sql): ")
                        restore_database(backup_file, 'BsAll')

                    case _:
                        print("Неверный ввод.")

        case 4:
            mod4()

        case 5:
            mod5()

        case 6:
            mod6()

        case 7:
            run_gui()

        case 8:
            open_readme()

        case _:
            print("Неверный ввод.")