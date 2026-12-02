import pandas as pd
from getpass import getpass
from sqlalchemy import create_engine, text, URL

# Datos de conexión
password = getpass("Introduce tu contraseña de MySQL: ")

connection_url = URL.create(
    "mysql+pymysql",
    username="root",
    password=password,
    host="localhost",
    port=3306,
    database="sakila"
)

# Crear el engine
engine = create_engine(connection_url)

# Comprobar la conexión
with engine.connect() as connection:
    result = connection.execute(text("SELECT DATABASE()"))
    print("Conectado a:", result.scalar())

def rentals_month (engine, month, year):
    query = (f"""
    SELECT * 
    FROM rental
    WHERE MONTH (rental_date) = {month}
        AND YEAR(rental_date) = {year}
    """)

    df = pd.read_sql(text(query), engine)
    return df

may_rentals = rentals_month(engine, 5, 2005)

print(may_rentals.shape)
print(may_rentals.head())

def rental_count_month(rentals, month, year):
    counts = rentals.groupby("customer_id").size()
    column_name = f"alquileres_{month:02d}_{year}"
    result = counts.reset_index(name=column_name)
    return result

may_counts = rental_count_month(may_rentals, 5, 2005)
print(may_counts.head())
print(may_counts.shape)

def compare_rentals(df1, df2):

    column1 = [col for col in df1.columns if col != "customer_id"][0]
    column2 = [col for col in df2.columns if col != "customer_id"][0]

    comparison = pd.merge(
        df1,
        df2,
        on="customer_id",
        how="inner"
    )

    comparison["diferencia"] = (
        comparison[column2] - comparison[column1]
    )

    return comparison


# ==========================================
# 5. EJECUCION Y COMPROBACION
# ==========================================

# Mayo de 2005
may_rentals = rentals_month(engine, 5, 2005)
may_counts = rental_count_month(may_rentals, 5, 2005)

# Junio de 2005
june_rentals = rentals_month(engine, 6, 2005)
june_counts = rental_count_month(june_rentals, 6, 2005)

# Comparacion de ambos meses
comparison = compare_rentals(may_counts, june_counts)


# ==========================================
# 6. RESULTADOS
# ==========================================

print("\n--- MAYO 2005 ---")
print("Total de alquileres:", len(may_rentals))
print("Clientes:", len(may_counts))

print("\n--- JUNIO 2005 ---")
print("Total de alquileres:", len(june_rentals))
print("Clientes:", len(june_counts))

print("\n--- COMPARACION MAYO VS JUNIO ---")
print(comparison.head(10))
print("\nDimensiones:", comparison.shape)

# Cerrar conexiones
engine.dispose()