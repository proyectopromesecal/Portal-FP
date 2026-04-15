-- =============================================
-- SQL Server Database Schema for Farmacias
-- =============================================

-- Create database (if it doesn't exist)
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'FarmaciasDB')
BEGIN
    CREATE DATABASE FarmaciasDB;
END
GO

USE FarmaciasDB;
GO

-- Create farmacias table
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'farmacias')
BEGIN
    CREATE TABLE farmacias (
        id INT IDENTITY(1,1) PRIMARY KEY,
        nombre NVARCHAR(200) NOT NULL,
        direccion NVARCHAR(500) NOT NULL,
        latitud FLOAT NOT NULL,
        longitud FLOAT NOT NULL,
        created_at DATETIME DEFAULT GETDATE(),
        updated_at DATETIME DEFAULT GETDATE()
    );
    
    -- Create index for better query performance
    CREATE INDEX idx_farmacias_location ON farmacias(latitud, longitud);
END
GO

-- Insert sample data
INSERT INTO farmacias (nombre, direccion, latitud, longitud) VALUES
('Farmacia Cruz Verde Centro', 'Av. Libertador Bernardo O''Higgins 1234, Santiago', -33.4489, -70.6693),
('Farmacia Ahumada Plaza de Armas', 'Paseo Ahumada 312, Santiago Centro', -33.4372, -70.6506),
('Farmacia Salcobrand Providencia', 'Av. Providencia 2594, Providencia', -33.4250, -70.6100),
('Farmacia Cruz Verde Las Condes', 'Av. Apoquindo 4900, Las Condes', -33.4050, -70.5700),
('Farmacia Ahumada Ñuñoa', 'Av. Irarrázaval 3500, Ñuñoa', -33.4560, -70.6000),
('Farmacia Salcobrand Maipú', 'Av. Pajaritos 1955, Maipú', -33.5100, -70.7600),
('Farmacia Cruz Verde Vitacura', 'Av. Vitacura 5250, Vitacura', -33.3900, -70.5500),
('Farmacia Ahumada La Florida', 'Av. Vicuña Mackenna 7110, La Florida', -33.5200, -70.5900);
GO

-- Create trigger to update updated_at timestamp
CREATE TRIGGER trg_farmacias_update
ON farmacias
AFTER UPDATE
AS
BEGIN
    UPDATE farmacias
    SET updated_at = GETDATE()
    FROM farmacias f
    INNER JOIN inserted i ON f.id = i.id;
END
GO

-- Verify data
SELECT * FROM farmacias;
GO
