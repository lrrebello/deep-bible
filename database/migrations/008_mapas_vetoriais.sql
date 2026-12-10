-- Mapas vetoriais são renderizados pelo frontend; o arquivo de imagem passa a ser opcional.
ALTER TABLE study_maps ALTER COLUMN storage_filename DROP NOT NULL;
