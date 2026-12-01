mod linalg;

use linalg::{trainer_can_see, Vec2};
use serde::{Deserialize, Serialize};
use wasm_bindgen::prelude::*;

const WIDTH: usize = 240;
const HEIGHT: usize = 160;
const BTN_UP: u8 = 1 << 0;
const BTN_DOWN: u8 = 1 << 1;
const BTN_LEFT: u8 = 1 << 2;
const BTN_RIGHT: u8 = 1 << 3;

// Atlas karakter: 4 arah (down, left, right, up) x 2 frame jalan, 16x32 piksel.
// Dibuat dari assets/player_model_sheet.jpg lewat tools/build_player_sprite.py.
const PLAYER_SPRITE: &[u8] = include_bytes!("player_sprite.bin");
const PLAYER_FRAME_W: usize = 16;
const PLAYER_FRAME_H: usize = 32;

// 0 = Rumput, 1 = Dinding, 2 = Lantai Es, 3 = Zona Angin
const MAP: [[u8; 15]; 10] = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 2, 2, 2, 2, 2, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 2, 2, 2, 2, 2, 0, 0, 1, 1, 0, 0, 1],
    [1, 0, 0, 2, 2, 2, 2, 2, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 3, 3, 3, 3, 3, 3, 3, 0, 1],
    [1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
];

#[allow(dead_code)]
#[derive(Serialize, Deserialize)]
pub struct SaveState {
    pub pos_x: f32,
    pub pos_y: f32,
    pub map_id: String,
}

#[wasm_bindgen]
pub struct GameEngine {
    buffer: Vec<u8>,
    player_pos: Vec2,
    player_vel: Vec2,
    trainer_pos: Vec2,
    trainer_dir: Vec2,
    spotted: bool,
    was_spotted: bool,
    spotted_count: u32,
    input_mask: u8,
    facing: u8,
    anim_tick: u32,
}

#[wasm_bindgen]
impl GameEngine {
    #[wasm_bindgen(constructor)]
    pub fn new(pos_x: f32, pos_y: f32, spotted_count: u32) -> Self {
        let mut engine = Self {
            buffer: vec![0; WIDTH * HEIGHT * 4],
            player_pos: Vec2::new(pos_x, pos_y),
            player_vel: Vec2::new(0.0, 0.0),
            trainer_pos: Vec2::new(176.0, 96.0),
            trainer_dir: Vec2::new(-1.0, 0.0),
            spotted: false,
            was_spotted: false,
            spotted_count,
            input_mask: 0,
            facing: 0,
            anim_tick: 0,
        };
        engine.render();
        engine
    }

    pub fn set_input(&mut self, mask: u8) {
        self.input_mask = mask;
    }

    pub fn get_buffer_ptr(&self) -> *const u8 {
        self.buffer.as_ptr()
    }

    pub fn is_spotted(&self) -> bool {
        self.spotted
    }

    pub fn get_spotted_count(&self) -> u32 {
        self.spotted_count
    }

    pub fn get_pos_x(&self) -> f32 {
        self.player_pos.x
    }

    pub fn get_pos_y(&self) -> f32 {
        self.player_pos.y
    }

    pub fn update(&mut self) {
        let mut input = Vec2::new(0.0, 0.0);
        if self.input_mask & BTN_UP != 0 {
            input.y -= 1.0;
        }
        if self.input_mask & BTN_DOWN != 0 {
            input.y += 1.0;
        }
        if self.input_mask & BTN_LEFT != 0 {
            input.x -= 1.0;
        }
        if self.input_mask & BTN_RIGHT != 0 {
            input.x += 1.0;
        }

        let moving = input.norm() > 0.0;
        if input.x > 0.0 {
            self.facing = 2; // kanan
        } else if input.x < 0.0 {
            self.facing = 1; // kiri
        } else if input.y > 0.0 {
            self.facing = 0; // bawah
        } else if input.y < 0.0 {
            self.facing = 3; // atas
        }
        self.anim_tick = if moving { self.anim_tick.wrapping_add(1) } else { 0 };

        let tile = self.tile_at(self.player_pos.x + 8.0, self.player_pos.y + 8.0);
        if tile == 2 {
            if input.norm() > 0.0 {
                let target = input.normalize().scale(1.6);
                self.player_vel = self.player_vel.add(target.sub(self.player_vel).scale(0.1));
            }
        } else {
            self.player_vel = input.normalize().scale(1.5);
        }

        // Zona angin (tile 3): tambahkan vektor dorongan konstan w = (0.5, 0.0).
        if tile == 3 {
            self.player_vel = self.player_vel.add(Vec2::new(0.5, 0.0));
        }

        let mut next = self.player_pos.add(self.player_vel);
        if self.hits_wall(next.x, self.player_pos.y) {
            self.player_vel = self.player_vel.slide_along_wall(Vec2::new(1.0, 0.0));
            next.x = self.player_pos.x;
        }
        if self.hits_wall(next.x, next.y) {
            self.player_vel = self.player_vel.slide_along_wall(Vec2::new(0.0, 1.0));
            next.y = self.player_pos.y;
        }
        self.player_pos = next;

        self.spotted = trainer_can_see(
            self.trainer_pos,
            self.trainer_dir,
            self.player_pos,
            72.0,
            60.0,
        );
        if self.spotted && !self.was_spotted {
            self.spotted_count += 1;
        }
        self.was_spotted = self.spotted;
        self.render();
    }

    fn tile_at(&self, px: f32, py: f32) -> u8 {
        let tx = (px.floor() as i32).div_euclid(16).clamp(0, 14) as usize;
        let ty = (py.floor() as i32).div_euclid(16).clamp(0, 9) as usize;
        MAP[ty][tx]
    }

    fn is_solid(&self, px: f32, py: f32) -> bool {
        self.tile_at(px, py) == 1
    }

    fn hits_wall(&self, x: f32, y: f32) -> bool {
        let min_x = x + 2.0;
        let max_x = x + 13.9;
        let min_y = y + 2.0;
        let max_y = y + 13.9;
        self.is_solid(min_x, min_y)
            || self.is_solid(max_x, min_y)
            || self.is_solid(min_x, max_y)
            || self.is_solid(max_x, max_y)
    }

    fn draw_rect(&mut self, x: i32, y: i32, w: i32, h: i32, rgba: [u8; 4]) {
        for dy in 0..h {
            for dx in 0..w {
                let (px, py) = (x + dx, y + dy);
                if px >= 0 && px < WIDTH as i32 && py >= 0 && py < HEIGHT as i32 {
                    let idx = ((py as usize) * WIDTH + (px as usize)) * 4;
                    self.buffer[idx..idx + 4].copy_from_slice(&rgba);
                }
            }
        }
    }

    fn draw_sprite(&mut self, x: i32, y: i32, frame: usize) {
        let base = frame * PLAYER_FRAME_W * PLAYER_FRAME_H * 4;
        for dy in 0..PLAYER_FRAME_H {
            for dx in 0..PLAYER_FRAME_W {
                let src = base + (dy * PLAYER_FRAME_W + dx) * 4;
                let alpha = PLAYER_SPRITE[src + 3];
                if alpha == 0 {
                    continue;
                }
                let (px, py) = (x + dx as i32, y + dy as i32);
                if px < 0 || px >= WIDTH as i32 || py < 0 || py >= HEIGHT as i32 {
                    continue;
                }
                let idx = ((py as usize) * WIDTH + (px as usize)) * 4;
                if alpha == 255 {
                    self.buffer[idx..idx + 4].copy_from_slice(&PLAYER_SPRITE[src..src + 4]);
                } else {
                    let a = alpha as u16;
                    for c in 0..3 {
                        let dst = self.buffer[idx + c] as u16;
                        let src_c = PLAYER_SPRITE[src + c] as u16;
                        self.buffer[idx + c] = ((src_c * a + dst * (255 - a)) / 255) as u8;
                    }
                    self.buffer[idx + 3] = 255;
                }
            }
        }
    }

    fn sprite_frame(&self) -> usize {
        let walk_frame = if self.anim_tick > 0 && (self.anim_tick / 8) % 2 == 1 {
            1
        } else {
            0
        };
        self.facing as usize * 2 + walk_frame
    }

    fn render(&mut self) {
        for ty in 0..10 {
            for tx in 0..15 {
                let c = match MAP[ty][tx] {
                    1 => [45, 90, 55, 255],
                    2 => [165, 225, 250, 255],
                    3 => [90, 200, 190, 255],
                    _ => [130, 200, 100, 255],
                };
                self.draw_rect(tx as i32 * 16, ty as i32 * 16, 16, 16, c);
            }
        }
        let (tx, ty) = (self.trainer_pos.x as i32, self.trainer_pos.y as i32);
        self.draw_rect(tx + 2, ty + 2, 12, 12, [40, 80, 220, 255]);
        // Indikator arah hadap Trainer
        let face_x = tx + 7 + (self.trainer_dir.x * 4.0) as i32;
        let face_y = ty + 7 + (self.trainer_dir.y * 4.0) as i32;
        self.draw_rect(face_x, face_y, 2, 2, [255, 235, 120, 255]);

        if self.spotted {
            self.draw_rect(tx + 6, ty - 12, 4, 8, [255, 50, 50, 255]);
            self.draw_rect(tx + 6, ty - 2, 4, 2, [255, 50, 50, 255]);
        }
        // Karakter pemain: sprite 16x32, kaki sejajar bagian bawah hitbox 16x16.
        let player_x = self.player_pos.x as i32;
        let player_y = self.player_pos.y as i32 + 16 - PLAYER_FRAME_H as i32;
        self.draw_sprite(player_x, player_y, self.sprite_frame());
    }
}
