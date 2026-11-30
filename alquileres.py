"""Comparo los alquileres de Sakila en mayo y junio de 2005.
Dependencias: pandas, sqlalchemy y pymysql. Ejecución: python alquileres.py
"""
from datetime import date
from getpass import getpass

import pandas as pd
from sqlalchemy import URL, create_engine, text


def rentals_month(engine, month, year):
    inicio = date(year, month, 1)
    fin = date(year + (month == 12), month % 12 + 1, 1)
    sql = text("""SELECT customer_id, rental_id, rental_date FROM rental
                  WHERE rental_date >= :inicio AND rental_date < :fin""")
    with engine.connect() as conn:
        return pd.read_sql(sql, conn, params={"inicio": inicio, "fin": fin})


def rental_count_month(df, month, year):
    return df.groupby("customer_id").size().reset_index(name=f"rentals_{month:02d}_{year}")


def compare_rentals(primero, segundo):
    # Cruzo por cliente para quedarme con quienes alquilaron en ambos meses.
    anterior, = primero.columns.drop("customer_id")
    actual, = segundo.columns.drop("customer_id")
    tabla = primero.merge(segundo, on="customer_id", how="inner", validate="one_to_one")
    tabla["difference"] = tabla[actual] - tabla[anterior]
    return tabla.sort_values(["difference", "customer_id"], ascending=[False, True])


if __name__ == "__main__":
    url = URL.create("mysql+pymysql", username=input("Usuario MySQL: "),
                     password=getpass("Contraseña: "), host="localhost", database="sakila")
    engine = create_engine(url)
    try:
        mayo = rental_count_month(rentals_month(engine, 5, 2005), 5, 2005)
        junio = rental_count_month(rentals_month(engine, 6, 2005), 6, 2005)
        tabla = compare_rentals(mayo, junio)
        cambio = tabla["difference"]
        print(tabla.to_string(index=False))
        print(f"Clientes activos en ambos meses: {len(tabla)}")
        print(f"Más alquileres en junio: {(cambio > 0).sum()}")
        print(f"Menos alquileres: {(cambio < 0).sum()}. Sin cambios: {(cambio == 0).sum()}")
    finally:
        engine.dispose()
