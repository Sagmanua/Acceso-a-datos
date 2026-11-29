CREATE DATABASE biblioteca CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE biblioteca;

CREATE TABLE libros (
    id INT AUTO_INCREMENT PRIMARY KEY,
    titulo VARCHAR(100),
    autor VARCHAR(100),
    ejemplares INT
) ENGINE = InnoDB;

INSERT INTO libros (titulo, autor, ejemplares) VALUES
    ('Don Quijote de la Mancha', 'Miguel de Cervantes', 3),
    ('Novelas ejemplares', 'Miguel de Cervantes', 1),
    ('La casa de Bernarda Alba', 'Federico García Lorca', 2),
    ('Romancero gitano', 'Federico García Lorca', 0);

SELECT * FROM libros ORDER BY id;

CREATE USER 'app_biblioteca'@'localhost' IDENTIFIED BY 'Biblio_2026';
GRANT EXECUTE ON biblioteca.* TO 'app_biblioteca'@'localhost';

DELIMITER //

CREATE PROCEDURE listar_libros()
SQL SECURITY DEFINER
BEGIN
    SELECT id, titulo, autor, ejemplares FROM libros ORDER BY id;
END //

CREATE PROCEDURE buscar_por_autor(IN p_autor VARCHAR(100))
SQL SECURITY DEFINER
BEGIN
    SELECT titulo, ejemplares FROM libros WHERE autor = p_autor ORDER BY id;
END //

CREATE PROCEDURE contar_libros(OUT p_total INT)
SQL SECURITY DEFINER
BEGIN
    SELECT COUNT(*) INTO p_total FROM libros;
END //

CREATE PROCEDURE prestar_libro(IN p_id INT)
SQL SECURITY DEFINER
BEGIN
    DECLARE v_ejemplares INT;
    DECLARE EXIT HANDLER FOR NOT FOUND
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'El libro no existe';

    SELECT ejemplares INTO v_ejemplares
    FROM libros WHERE id = p_id
    FOR UPDATE;

    IF v_ejemplares IS NULL OR v_ejemplares <= 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'No quedan ejemplares';
    END IF;

    UPDATE libros SET ejemplares = ejemplares - 1 WHERE id = p_id;
END //

DELIMITER ;

-- Pruebas individuales en Workbench:
-- CALL listar_libros();
-- CALL buscar_por_autor('Federico García Lorca');
-- CALL contar_libros(@total);
-- SELECT @total;
-- CALL prestar_libro(4);  -- Error esperado: No quedan ejemplares.
-- Para repetir la demostración de Python:
-- UPDATE libros SET ejemplares = 3 WHERE id = 1;
