-- Tambah kolom statistik untuk mencatat berapa kali pemain terdeteksi Trainer.
ALTER TABLE player_saves ADD COLUMN spotted_count INTEGER NOT NULL DEFAULT 0;
