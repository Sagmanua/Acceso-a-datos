from typing import Optional

from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


# Paso 1. Conectar con SQLite.
engine = create_engine("sqlite:///biblioteca.db")


# Paso 2. Crear la base declarativa.
class Base(DeclarativeBase):
    pass


# Paso 3. Mapear la clase Libro a la tabla libros.
class Libro(Base):
    __tablename__ = "libros"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str]
    autor: Mapped[str]
    paginas: Mapped[Optional[int]]


def main() -> None:
    # Paso 4. Crear la tabla.
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        # Paso 5. Guardar los tres libros.
        session.add(Libro(titulo="Don Quijote de la Mancha", autor="Miguel de Cervantes", paginas=1250))
        session.add(Libro(titulo="La casa de los espíritus", autor="Isabel Allende", paginas=480))
        session.add(Libro(titulo="Platero y yo", autor="Juan Ramón Jiménez"))
        session.commit()

        # Paso 6. Consultar por id y por número de páginas.
        quijote = session.get(Libro, 1)
        print(f"{quijote.titulo} - {quijote.autor}")

        libros_extensos = select(Libro).where(Libro.paginas > 400).order_by(Libro.id)
        for libro in session.scalars(libros_extensos):
            print(libro.titulo, libro.paginas)

        # Paso 7. Actualizar las páginas de Platero y yo.
        platero = session.get(Libro, 3)
        platero.paginas = 150
        session.commit()

        # Paso 8. Eliminar La casa de los espíritus.
        casa = session.get(Libro, 2)
        session.delete(casa)
        session.commit()

        # Paso 9. Mostrar los libros restantes en orden de id.
        for libro in session.scalars(select(Libro).order_by(Libro.id)):
            print(libro.id, libro.titulo, libro.paginas)


if __name__ == "__main__":
    main()
