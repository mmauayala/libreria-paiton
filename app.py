from fastapi import FastAPI, HTTPException, status

from database import Autor, Libro, Editorial, db_session
from schema import (
    CreacionAutor,
    CreacionLibro,
    CreacionEditorial,
    RespuestaAutor,
    RespuestaLibro,
    RespuestaEditorial,

)


app = FastAPI()


@app.middleware("http")
def cerrar_sesion_bd(request, call_next):
    try:
        return call_next(request)
    finally:
        db_session.remove()

@app.get("/autores/por-dominio", response_model=list[RespuestaAutor])
def obtener_autores_por_dominio(dominio: str):
    try:
        autores = Autor.query.filter(Autor.email.ilike(f"%@{dominio}")).all()
        return autores
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al filtrar autores por dominio: {e}",
        )

@app.get("/autores", response_model=list[RespuestaAutor])
def obtener_autores():
    try:
        return Autor.query.all()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar obtener los autores: {e}",
        )


@app.get("/autores/{autor_id}", response_model=RespuestaAutor)
def obtener_autores_por_id(autor_id: int):
    try:
        autor = Autor.query.get(autor_id)

        if not autor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Autor no encontrado",
            )

        return autor

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar obtener el autor con ID {autor_id}: {e}",
        )


@app.put("/autores/{autor_id}", response_model=RespuestaAutor)
def actualizar_autor(autor_id: int, autor_data: CreacionAutor):
    try:

        autor = Autor.query.get(autor_id)

        if not autor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El autor no existe",
            )

        autor.nombre = autor_data.nombre
        autor.nacionalidad = autor_data.nacionalidad
        autor.email = autor_data.email

        db_session.commit()
        db_session.refresh(autor)

        return autor
    except HTTPException:
        raise
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar actualizar el autor con ID {autor_id}: {e}",
        )



@app.post("/autores", status_code=status.HTTP_201_CREATED, response_model=RespuestaAutor)
def crear_autor(autor_data: CreacionAutor):
    try:
        autor = Autor(
            nombre=autor_data.nombre,
            nacionalidad=autor_data.nacionalidad,
            email=autor_data.email
        )

        db_session.add(autor)
        db_session.commit()
        db_session.refresh(autor)

        return autor
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar crear el autor: {e}",
        )


@app.delete("/autores/{autor_id}")
def eliminar_autor(autor_id: int):
    try:
        autor = Autor.query.get(autor_id)

        if not autor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Autor no encontrado",
            )

        db_session.delete(autor)
        db_session.commit()

        return {"mensaje": "Autor eliminado"}

    except HTTPException:
        raise
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar eliminar el autor con ID {autor_id}: {e}",
        )


## Ordenamiento ascendente y límites, busqueda por id
@app.get("/autores/{autor_id}/libros/mas-antiguos", response_model=list[RespuestaLibro])
def obtener_libros_mas_antiguos_autor(autor_id: int):
    try:
        autor = Autor.query.get(autor_id)
        if not autor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Autor no encontrado",
            )

        libros = Libro.query.filter(Libro.autor_id == autor_id).order_by(Libro.anio_edicion.asc()).limit(3).all()
        
        return libros
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al obtener los libros más antiguos: {e}",
        )


## Filtrar por string exacto
@app.get("/autores/nacionalidad/{nacionalidad}", response_model=list[RespuestaAutor])
def obtener_autores_por_nacionalidad(nacionalidad: str):
    try:
        autores = Autor.query.filter(Autor.nacionalidad.ilike(nacionalidad)).all()
        return autores
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al filtrar autores por nacionalidad: {e}",
        )
    
@app.get("/editoriales", response_model=list[RespuestaEditorial])
def obtener_editoriales():
    try:
        return Editorial.query.all()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar obtener las editoriales: {e}",
        )

@app.get("/editoriales/{editorial_id}", response_model=RespuestaEditorial)
def obtener_editorial_por_id(editorial_id: int):
    try:
        editorial = Editorial.query.get(editorial_id)

        if not editorial:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Editorial no encontrada",
            )

        return editorial
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar obtener las editoriales: {e}",
        )

## Ordenamiento descendente, busqueda por id
@app.get("/editoriales/{editorial_id}/libros/recientes", response_model=list[RespuestaLibro])
def obtener_libros_recientes_editorial(editorial_id: int, desde_anio: int = 2020):
    try:
        editorial = Editorial.query.get(editorial_id)
        if not editorial:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Editorial no encontrada",
            )

        libros = Libro.query.filter(Libro.editorial_id == editorial_id, Libro.anio_edicion >= desde_anio).order_by(Libro.anio_edicion.desc()).all()
        
        return libros
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al obtener los libros recientes: {e}",
        )


@app.post("/editoriales", status_code=status.HTTP_201_CREATED, response_model=RespuestaEditorial)
def crear_editorial(editorial_data: CreacionEditorial):
    try:
        existe_editorial = Editorial.query.filter_by(nombre=editorial_data.nombre).first()

        if existe_editorial:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La editorial ya existe",
            )

        editorial = Editorial(
            nombre=editorial_data.nombre,
            pais=editorial_data.pais,
        )

        db_session.add(editorial)
        db_session.commit()
        db_session.refresh(editorial)

        return editorial
    except HTTPException:
        raise
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar crear la editorial: {e}",
        )

@app.put("/editoriales/{editorial_id}", response_model=RespuestaEditorial)
def actualizar_editorial(editorial_id: int, editorial_data: CreacionEditorial):
    try:

        editorial = Editorial.query.get(editorial_id)

        if not editorial:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La editorial no existe",
            )

        editorial.nombre = editorial_data.nombre
        editorial.pais = editorial_data.pais

        db_session.commit()
        db_session.refresh(editorial)

        return editorial
    except HTTPException:
        raise
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar actualizar el editorial con ID {editorial_id}: {e}",
        )

## Libros por editorial
@app.get("/editorial/{editorial_pedida}/libros/mayor_precio", response_model=list[RespuestaLibro])
def obtener_libros_caros(editorial_pedida: int):
    try:
        libros = Libro.query.filter(Libro.editorial_id == editorial_pedida).order_by(Libro.precio.desc()).limit(5).all()
        
        return libros

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar obtener libros: {e}",
        )

## Excluir un id
@app.get("/libros/excluir-autor/{autor_id}", response_model=list[RespuestaLibro])
def obtener_libros_excluyendo_autor(autor_id: int):
    try:
        libros = (
            Libro.query.filter(Libro.autor_id != autor_id)
            .order_by(Libro.titulo.asc())
            .all()
        )
        return libros
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al excluir libros del autor: {e}",
        )

## Filtrar por comparacion de int
@app.get("/libros/entre-anios", response_model=list[RespuestaLibro])
def obtener_libros_entre_anios(anio_inicio: int, anio_fin: int):
    try:
        if anio_inicio > anio_fin:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El año de inicio no puede ser mayor al año de fin",
            )

        libros = Libro.query.filter(Libro.anio_edicion.between(anio_inicio, anio_fin)).order_by(Libro.anio_edicion.desc()).all()
        
        return libros
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al filtrar libros entre años: {e}",
        )

@app.get("/libros", response_model=list[RespuestaLibro])
def obtener_libros():
    try:
        return Libro.query.all()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar obtener los libros: {e}",
        )


## Filtrar por rango de numeros
@app.get("/libros/rango-precio", response_model=list[RespuestaLibro])
def obtener_libros_por_rango_precio(precio_max: float, precio_min: float = 0):
    try:
        if precio_min > precio_max:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El precio mínimo no puede ser mayor al precio máximo",
            )

        libros = Libro.query.filter(Libro.precio >= precio_min,Libro.precio <= precio_max,).order_by(Libro.precio.asc()).all()
        
        return libros
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al filtrar por rango de precio: {e}",
        )

@app.get("/libros/{libro_id}", response_model=RespuestaLibro)
def obtener_libro(libro_id: int):
    try:
        libro = Libro.query.get(libro_id)

        if not libro:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Libro no encontrado",
            )

        return libro
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar obtener el libro con ID {libro_id}: {e}",
        )


@app.post("/libros", status_code=status.HTTP_201_CREATED, response_model=RespuestaLibro)
def crear_libro(libro_data: CreacionLibro):
    try:
        autor = Autor.query.get(libro_data.autor_id)

        if not autor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El autor no existe",
            )

        new_libro = Libro(
            titulo = libro_data.titulo,
            anio_edicion = libro_data.anio_edicion,
            precio = libro_data.precio,
            autor_id = libro_data.autor_id,
            editorial_id = libro_data.editorial_id
        )

        db_session.add(new_libro)
        db_session.commit()
        db_session.refresh(new_libro)

        return new_libro
    except HTTPException:
        raise
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar crear el libro: {e}",
        )


@app.put("/libros/{libro_id}", response_model=RespuestaLibro)
def actualizar_libro(libro_id: int, libro_data: CreacionLibro):
    try:
        libro = Libro.query.get(libro_id)

        if not libro:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Libro no encontrado",
            )

        autor = Autor.query.get(libro_data.autor_id)

        if not autor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El autor no existe",
            )
        
        editorial = Editorial.query.get(libro_data.editorial_id)

        if not editorial:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El editorial no existe",
            )

        libro.titulo = libro_data.titulo
        libro.anio_edicion = libro_data.anio_edicion
        libro.precio = libro_data.precio
        libro.autor_id = libro_data.autor_id
        libro.editorial_id = libro_data.editorial_id

        db_session.commit()
        db_session.refresh(libro)

        return libro
    except HTTPException:
        raise
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar actualizar el libro con ID {libro_id}: {e}",
        )


@app.delete("/libros/{libro_id}")
def eliminar_libro(libro_id: int):
    try:
        libro = Libro.query.get(libro_id)

        if not libro:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Libro no encontrado",
            )

        db_session.delete(libro)
        db_session.commit()

        return {"mensaje": "Libro eliminado"}
    except HTTPException:
        raise
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar eliminar el libro con ID {libro_id}: {e}",
        )

@app.get("/libros/{anio_edicion}/edicion-superior", response_model=list[RespuestaLibro])
def obtener_edicion_superior(anio_edicion: int):
    try:
        libros = Libro.query.filter(Libro.anio_edicion >= anio_edicion).all()
        
        return libros

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al intentar obtener libros: {e}",
        )

##Joins entre tablas relacionadas
@app.get("/libros/por-nacionalidad-autor", response_model=list[RespuestaLibro])
def obtener_libros_por_nacionalidad_autor(nacionalidad: str):
    try:
        libros = (
            Libro.query.join(Autor)
            .filter(Autor.nacionalidad.ilike(nacionalidad))
            .all()
        )
        return libros
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al filtrar libros por nacionalidad del autor: {e}",
        )

@app.get("/libros/por-pais-editorial/{pais}", response_model=list[RespuestaLibro])
def obtener_libros_por_pais_editorial(pais: str):
    try:
        libros = (
            Libro.query.join(Editorial)
            .filter(Editorial.pais.ilike(pais))
            .all()
        )
        return libros
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocurrió un error al filtrar libros por país de la editorial: {e}",
        )

## @app.get("/products/best-sellers", status_code=status.HTTP_200_OK, response_model=list[ProductResponse])
## def get_best_sellers():
##    try:
##        products = Products.query.join(CartItems).group_by(Products.id).order_by(func.sum(CartItems.quantity).desc()).limit(5).all()
##        
##        return products
##    except Exception as e:
##        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"An error occurred while trying to get best-selling products: {e}")

