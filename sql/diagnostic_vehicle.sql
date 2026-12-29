-- БД2, MySQL 8. Выполнить до обновления кода ЦМС.
-- NULL означает, что при создании диагностики сведения о ТС не сохранялись.
-- Повторный запуск оставляет существующие данные без изменений.
SET @diagnostic_ddl = IF(
    EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = 'suntel' AND table_name = 'devices_diagnostics'
          AND column_name = 'vehicle_snapshot'
    ),
    'SELECT ''vehicle_snapshot already exists'' AS result',
    'ALTER TABLE `suntel`.`devices_diagnostics` ADD COLUMN `vehicle_snapshot` JSON NULL, ALGORITHM=INSTANT'
);
PREPARE diagnostic_stmt FROM @diagnostic_ddl;
EXECUTE diagnostic_stmt;
DEALLOCATE PREPARE diagnostic_stmt;

SHOW COLUMNS FROM `suntel`.`devices_diagnostics` LIKE 'vehicle_snapshot';
