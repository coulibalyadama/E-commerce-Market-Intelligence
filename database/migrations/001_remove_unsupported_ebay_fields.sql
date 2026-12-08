BEGIN;

DROP VIEW IF EXISTS analytics.stg_product_observations;

DO $$
DECLARE
    current_column TEXT;
    has_values BOOLEAN;
BEGIN
    FOREACH current_column IN ARRAY ARRAY['brand', 'rating', 'stock']
    LOOP
        IF EXISTS (
            SELECT 1
            FROM information_schema.columns AS c
            WHERE c.table_schema = 'public'
              AND c.table_name = 'product_observations'
              AND c.column_name = current_column
        ) THEN
            EXECUTE format(
                'SELECT EXISTS (SELECT 1 FROM public.product_observations WHERE %I IS NOT NULL)',
                current_column
            ) INTO has_values;

            IF NOT has_values THEN
                EXECUTE format(
                    'ALTER TABLE public.product_observations DROP COLUMN %I',
                    current_column
                );
            END IF;
        END IF;
    END LOOP;
END
$$;

COMMIT;
