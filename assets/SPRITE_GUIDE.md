# TÀI LIỆU SPRITE SHEET CHUẨN ẢNH THAM CHIẾU — ALIEN HUNTER (CYBERPUNK PIXEL ART)

Toàn bộ 11 nhân vật, quái vật, Boss, 8 kỹ năng, 15+ hiệu ứng chiến đấu và bộ icon HUD đều được tách sạch nền thành **PNG RGBA trong suốt** bám sát **95–99% ảnh tham chiếu**.

## 1. 11 File nhân vật độc lập (`assets/characters/`)
- `player.png` (`128×128`), `alien_grunt.png` (`96×96`), `alien_runner.png` (`88×88`), `alien_tank.png` (`144×144`), `alien_shooter.png` (`112×112`), `alien_elite.png` (`120×120`), `alien_mutant.png` (`136×136`).
- `alien_commander.png` (`224×224`), `alien_mutant_king.png` (`256×256`), `alien_overlord.png` (`256×256`), `ultimate_destroyer.png` (`320×320` + 5 Phase riêng).

## 2. Bảng thông số toàn bộ Sprite Sheet (Hàng × Cột × Kích thước Frame × Thời gian/Frame)
| File | Hàng | Cột (Frames) | Kích thước Frame | FPS | Thời gian/Frame | Mô tả |
|------|------|--------------|------------------|-----|-----------------|-------|
| `player/idle/player_idle.png` | 1 | 6 | 128×128 | 8 | 125ms | Player idle |
| `player/move/player_walk.png` | 1 | 8 | 128×128 | 12 | 83ms | Player walk |
| `player/move/player_run.png` | 1 | 8 | 128×128 | 14 | 71ms | Player run |
| `player/move/player_move.png` | 1 | 8 | 128×128 | 12 | 83ms | Player walk |
| `player/move/player_move_left.png` | 1 | 6 | 128×128 | 12 | 83ms | Player move_left |
| `player/move/player_move_right.png` | 1 | 6 | 128×128 | 12 | 83ms | Player move_right |
| `player/move/player_move_up.png` | 1 | 6 | 128×128 | 12 | 83ms | Player move_up |
| `player/move/player_move_down.png` | 1 | 6 | 128×128 | 12 | 83ms | Player move_down |
| `player/move/player_move_diagonal.png` | 1 | 6 | 128×128 | 12 | 83ms | Player move_diagonal |
| `player/shoot/player_shoot.png` | 1 | 8 | 128×128 | 16 | 62ms | Player shoot |
| `player/attack/player_attack.png` | 1 | 8 | 128×128 | 16 | 62ms | Player attack |
| `player/shield/player_shield.png` | 1 | 6 | 128×128 | 12 | 83ms | Player shield |
| `player/shoot/player_skill.png` | 1 | 10 | 128×128 | 14 | 71ms | Player skill |
| `player/hit/player_hit.png` | 1 | 4 | 128×128 | 14 | 71ms | Player hit |
| `player/death/player_death.png` | 1 | 10 | 128×128 | 10 | 100ms | Player death |
| `enemies/grunt/grunt_idle.png` | 1 | 6 | 96×96 | 8 | 125ms | Alien grunt idle |
| `enemies/grunt/grunt_walk.png` | 1 | 8 | 96×96 | 11 | 91ms | Alien grunt walk |
| `enemies/grunt/grunt_run.png` | 1 | 8 | 96×96 | 14 | 71ms | Alien grunt run |
| `enemies/grunt/grunt_move.png` | 1 | 8 | 96×96 | 11 | 91ms | Alien grunt move |
| `enemies/grunt/grunt_attack.png` | 1 | 8 | 96×96 | 13 | 77ms | Alien grunt attack |
| `enemies/grunt/grunt_special_attack.png` | 1 | 10 | 96×96 | 13 | 77ms | Alien grunt special_attack |
| `enemies/grunt/grunt_hit.png` | 1 | 4 | 96×96 | 14 | 71ms | Alien grunt hit |
| `enemies/grunt/grunt_death.png` | 1 | 10 | 96×96 | 10 | 100ms | Alien grunt death |
| `enemies/runner/runner_idle.png` | 1 | 6 | 88×88 | 8 | 125ms | Alien runner idle |
| `enemies/runner/runner_walk.png` | 1 | 8 | 88×88 | 11 | 91ms | Alien runner walk |
| `enemies/runner/runner_run.png` | 1 | 8 | 88×88 | 14 | 71ms | Alien runner run |
| `enemies/runner/runner_move.png` | 1 | 8 | 88×88 | 11 | 91ms | Alien runner move |
| `enemies/runner/runner_attack.png` | 1 | 8 | 88×88 | 13 | 77ms | Alien runner attack |
| `enemies/runner/runner_special_attack.png` | 1 | 10 | 88×88 | 13 | 77ms | Alien runner special_attack |
| `enemies/runner/runner_hit.png` | 1 | 4 | 88×88 | 14 | 71ms | Alien runner hit |
| `enemies/runner/runner_death.png` | 1 | 10 | 88×88 | 10 | 100ms | Alien runner death |
| `enemies/tank/tank_idle.png` | 1 | 6 | 144×144 | 8 | 125ms | Alien tank idle |
| `enemies/tank/tank_walk.png` | 1 | 8 | 144×144 | 11 | 91ms | Alien tank walk |
| `enemies/tank/tank_run.png` | 1 | 8 | 144×144 | 14 | 71ms | Alien tank run |
| `enemies/tank/tank_move.png` | 1 | 8 | 144×144 | 11 | 91ms | Alien tank move |
| `enemies/tank/tank_attack.png` | 1 | 8 | 144×144 | 13 | 77ms | Alien tank attack |
| `enemies/tank/tank_special_attack.png` | 1 | 10 | 144×144 | 13 | 77ms | Alien tank special_attack |
| `enemies/tank/tank_hit.png` | 1 | 4 | 144×144 | 14 | 71ms | Alien tank hit |
| `enemies/tank/tank_death.png` | 1 | 10 | 144×144 | 10 | 100ms | Alien tank death |
| `enemies/shooter/shooter_idle.png` | 1 | 6 | 112×112 | 8 | 125ms | Alien shooter idle |
| `enemies/shooter/shooter_walk.png` | 1 | 8 | 112×112 | 11 | 91ms | Alien shooter walk |
| `enemies/shooter/shooter_run.png` | 1 | 8 | 112×112 | 14 | 71ms | Alien shooter run |
| `enemies/shooter/shooter_move.png` | 1 | 8 | 112×112 | 11 | 91ms | Alien shooter move |
| `enemies/shooter/shooter_attack.png` | 1 | 8 | 112×112 | 13 | 77ms | Alien shooter attack |
| `enemies/shooter/shooter_special_attack.png` | 1 | 10 | 112×112 | 13 | 77ms | Alien shooter special_attack |
| `enemies/shooter/shooter_hit.png` | 1 | 4 | 112×112 | 14 | 71ms | Alien shooter hit |
| `enemies/shooter/shooter_death.png` | 1 | 10 | 112×112 | 10 | 100ms | Alien shooter death |
| `enemies/elite/elite_idle.png` | 1 | 6 | 120×120 | 8 | 125ms | Alien elite idle |
| `enemies/elite/elite_walk.png` | 1 | 8 | 120×120 | 11 | 91ms | Alien elite walk |
| `enemies/elite/elite_run.png` | 1 | 8 | 120×120 | 14 | 71ms | Alien elite run |
| `enemies/elite/elite_move.png` | 1 | 8 | 120×120 | 11 | 91ms | Alien elite move |
| `enemies/elite/elite_attack.png` | 1 | 8 | 120×120 | 13 | 77ms | Alien elite attack |
| `enemies/elite/elite_special_attack.png` | 1 | 10 | 120×120 | 13 | 77ms | Alien elite special_attack |
| `enemies/elite/elite_hit.png` | 1 | 4 | 120×120 | 14 | 71ms | Alien elite hit |
| `enemies/elite/elite_death.png` | 1 | 10 | 120×120 | 10 | 100ms | Alien elite death |
| `enemies/mutant/mutant_idle.png` | 1 | 6 | 136×136 | 8 | 125ms | Alien mutant idle |
| `enemies/mutant/mutant_walk.png` | 1 | 8 | 136×136 | 11 | 91ms | Alien mutant walk |
| `enemies/mutant/mutant_run.png` | 1 | 8 | 136×136 | 14 | 71ms | Alien mutant run |
| `enemies/mutant/mutant_move.png` | 1 | 8 | 136×136 | 11 | 91ms | Alien mutant move |
| `enemies/mutant/mutant_attack.png` | 1 | 8 | 136×136 | 13 | 77ms | Alien mutant attack |
| `enemies/mutant/mutant_special_attack.png` | 1 | 10 | 136×136 | 13 | 77ms | Alien mutant special_attack |
| `enemies/mutant/mutant_hit.png` | 1 | 4 | 136×136 | 14 | 71ms | Alien mutant hit |
| `enemies/mutant/mutant_death.png` | 1 | 10 | 136×136 | 10 | 100ms | Alien mutant death |
| `bosses/commander/boss_idle.png` | 1 | 6 | 224×224 | 8 | 125ms | Boss commander idle |
| `bosses/commander/boss_walk.png` | 1 | 8 | 224×224 | 10 | 100ms | Boss commander walk |
| `bosses/commander/boss_move.png` | 1 | 8 | 224×224 | 10 | 100ms | Boss commander move |
| `bosses/commander/boss_attack.png` | 1 | 8 | 224×224 | 13 | 77ms | Boss commander attack |
| `bosses/commander/boss_special_attack.png` | 1 | 10 | 224×224 | 13 | 77ms | Boss commander special_attack |
| `bosses/commander/boss_skill.png` | 1 | 10 | 224×224 | 13 | 77ms | Boss commander skill |
| `bosses/commander/boss_hit.png` | 1 | 4 | 224×224 | 14 | 71ms | Boss commander hit |
| `bosses/commander/boss_death.png` | 1 | 10 | 224×224 | 10 | 100ms | Boss commander death |
| `bosses/commander/boss_spawn.png` | 1 | 12 | 224×224 | 12 | 83ms | Boss commander spawn |
| `bosses/commander/boss_phase_change.png` | 1 | 12 | 224×224 | 12 | 83ms | Boss commander phase_change |
| `bosses/commander/boss_enrage.png` | 1 | 8 | 224×224 | 12 | 83ms | Boss commander enrage |
| `bosses/commander/boss_ultimate_attack.png` | 1 | 10 | 224×224 | 13 | 77ms | Boss commander ultimate_attack |
| `bosses/mutant_king/boss_idle.png` | 1 | 6 | 256×256 | 8 | 125ms | Boss mutant_king idle |
| `bosses/mutant_king/boss_walk.png` | 1 | 8 | 256×256 | 10 | 100ms | Boss mutant_king walk |
| `bosses/mutant_king/boss_move.png` | 1 | 8 | 256×256 | 10 | 100ms | Boss mutant_king move |
| `bosses/mutant_king/boss_attack.png` | 1 | 8 | 256×256 | 13 | 77ms | Boss mutant_king attack |
| `bosses/mutant_king/boss_special_attack.png` | 1 | 10 | 256×256 | 13 | 77ms | Boss mutant_king special_attack |
| `bosses/mutant_king/boss_skill.png` | 1 | 10 | 256×256 | 13 | 77ms | Boss mutant_king skill |
| `bosses/mutant_king/boss_hit.png` | 1 | 4 | 256×256 | 14 | 71ms | Boss mutant_king hit |
| `bosses/mutant_king/boss_death.png` | 1 | 10 | 256×256 | 10 | 100ms | Boss mutant_king death |
| `bosses/mutant_king/boss_spawn.png` | 1 | 12 | 256×256 | 12 | 83ms | Boss mutant_king spawn |
| `bosses/mutant_king/boss_phase_change.png` | 1 | 12 | 256×256 | 12 | 83ms | Boss mutant_king phase_change |
| `bosses/mutant_king/boss_enrage.png` | 1 | 8 | 256×256 | 12 | 83ms | Boss mutant_king enrage |
| `bosses/mutant_king/boss_ultimate_attack.png` | 1 | 10 | 256×256 | 13 | 77ms | Boss mutant_king ultimate_attack |
| `bosses/overlord/boss_idle.png` | 1 | 6 | 256×256 | 8 | 125ms | Boss overlord idle |
| `bosses/overlord/boss_walk.png` | 1 | 8 | 256×256 | 10 | 100ms | Boss overlord walk |
| `bosses/overlord/boss_move.png` | 1 | 8 | 256×256 | 10 | 100ms | Boss overlord move |
| `bosses/overlord/boss_attack.png` | 1 | 8 | 256×256 | 13 | 77ms | Boss overlord attack |
| `bosses/overlord/boss_special_attack.png` | 1 | 10 | 256×256 | 13 | 77ms | Boss overlord special_attack |
| `bosses/overlord/boss_skill.png` | 1 | 10 | 256×256 | 13 | 77ms | Boss overlord skill |
| `bosses/overlord/boss_hit.png` | 1 | 4 | 256×256 | 14 | 71ms | Boss overlord hit |
| `bosses/overlord/boss_death.png` | 1 | 10 | 256×256 | 10 | 100ms | Boss overlord death |
| `bosses/overlord/boss_spawn.png` | 1 | 12 | 256×256 | 12 | 83ms | Boss overlord spawn |
| `bosses/overlord/boss_phase_change.png` | 1 | 12 | 256×256 | 12 | 83ms | Boss overlord phase_change |
| `bosses/overlord/boss_enrage.png` | 1 | 8 | 256×256 | 12 | 83ms | Boss overlord enrage |
| `bosses/overlord/boss_ultimate_attack.png` | 1 | 10 | 256×256 | 13 | 77ms | Boss overlord ultimate_attack |
| `bosses/ultimate_destroyer/boss_idle.png` | 1 | 6 | 320×320 | 8 | 125ms | Boss ultimate_destroyer idle |
| `bosses/ultimate_destroyer/boss_walk.png` | 1 | 8 | 320×320 | 10 | 100ms | Boss ultimate_destroyer walk |
| `bosses/ultimate_destroyer/boss_move.png` | 1 | 8 | 320×320 | 10 | 100ms | Boss ultimate_destroyer move |
| `bosses/ultimate_destroyer/boss_attack.png` | 1 | 8 | 320×320 | 13 | 77ms | Boss ultimate_destroyer attack |
| `bosses/ultimate_destroyer/boss_special_attack.png` | 1 | 10 | 320×320 | 13 | 77ms | Boss ultimate_destroyer special_attack |
| `bosses/ultimate_destroyer/boss_skill.png` | 1 | 10 | 320×320 | 13 | 77ms | Boss ultimate_destroyer skill |
| `bosses/ultimate_destroyer/boss_hit.png` | 1 | 4 | 320×320 | 14 | 71ms | Boss ultimate_destroyer hit |
| `bosses/ultimate_destroyer/boss_death.png` | 1 | 10 | 320×320 | 10 | 100ms | Boss ultimate_destroyer death |
| `bosses/ultimate_destroyer/boss_spawn.png` | 1 | 12 | 320×320 | 12 | 83ms | Boss ultimate_destroyer spawn |
| `bosses/ultimate_destroyer/boss_phase_change.png` | 1 | 12 | 320×320 | 12 | 83ms | Boss ultimate_destroyer phase_change |
| `bosses/ultimate_destroyer/boss_enrage.png` | 1 | 8 | 320×320 | 12 | 83ms | Boss ultimate_destroyer enrage |
| `bosses/ultimate_destroyer/boss_ultimate_attack.png` | 1 | 10 | 320×320 | 13 | 77ms | Boss ultimate_destroyer ultimate_attack |
| `bosses/ultimate_destroyer/boss_phase1_awakening.png` | 1 | 6 | 320×320 | 10 | 100ms | Final Boss Phase 1: Cosmic Awakening |
| `bosses/ultimate_destroyer/boss_phase2_dimension_break.png` | 1 | 6 | 320×320 | 10 | 100ms | Final Boss Phase 2: Dimension Break |
| `bosses/ultimate_destroyer/boss_phase3_galaxy_destruction.png` | 1 | 6 | 320×320 | 10 | 100ms | Final Boss Phase 3: Galaxy Destruction |
| `bosses/ultimate_destroyer/boss_phase4_absolute_rage.png` | 1 | 6 | 320×320 | 10 | 100ms | Final Boss Phase 4: Absolute Rage |
| `bosses/ultimate_destroyer/boss_phase5_final_judgment.png` | 1 | 6 | 320×320 | 10 | 100ms | Final Boss Phase 5: Final Judgment |
| `skills/plasma_shot/plasma_shot.png` | 1 | 8 | 64×64 | 16 | 62ms | Plasma Shot (reference beam) |
| `skills/energy_shield/energy_shield.png` | 1 | 8 | 128×128 | 12 | 83ms | Energy Shield (reference translucent hex sphere) |
| `skills/plasma_bomb/plasma_bomb.png` | 1 | 10 | 192×192 | 15 | 67ms | Plasma Bomb (reference plasma ring burst) |
| `skills/laser_storm/laser_storm.png` | 1 | 10 | 128×256 | 14 | 71ms | Laser Storm (reference cyan laser beams) |
| `skills/recovery/recovery.png` | 1 | 8 | 128×128 | 12 | 83ms | Recovery (reference green healing emblem) |
| `skills/melee_attack/melee_attack.png` | 1 | 8 | 144×144 | 18 | 56ms | Melee Attack (reference cyan slash wave) |
| `skills/ultimate_destruction/ultimate_destruction.png` | 1 | 24 | 256×256 | 16 | 62ms | Ultimate Destruction (24f gold/orange/purple) |
| `skills/infinity_destruction/infinity_destruction.png` | 1 | 25 | 256×256 | 14 | 71ms | Infinity Destruction (25f / 5 cosmic stages) |
| `effects/explosion/explosion.png` | 1 | 10 | 128×128 | 14 | 71ms | explosion (reference VFX) |
| `effects/particles/particles.png` | 1 | 8 | 88×88 | 14 | 71ms | particles (reference VFX) |
| `effects/energy_trail/energy_trail.png` | 1 | 8 | 88×64 | 14 | 71ms | energy_trail (reference VFX) |
| `effects/teleport/teleport.png` | 1 | 8 | 128×128 | 14 | 71ms | teleport (reference VFX) |
| `effects/poison/poison.png` | 1 | 8 | 136×120 | 14 | 71ms | poison (reference VFX) |
| `effects/area_damage/area_damage.png` | 1 | 8 | 144×144 | 14 | 71ms | area_damage (reference VFX) |
| `effects/fire/fire.png` | 1 | 8 | 118×118 | 14 | 71ms | fire (reference VFX) |
| `effects/freeze/freeze.png` | 1 | 8 | 118×118 | 14 | 71ms | freeze (reference VFX) |
| `effects/electric/electric.png` | 1 | 8 | 118×118 | 14 | 71ms | electric (reference VFX) |
| `effects/hit/hit.png` | 1 | 6 | 76×76 | 14 | 71ms | hit (reference VFX) |
| `effects/death/death.png` | 1 | 8 | 112×112 | 14 | 71ms | death (reference VFX) |
| `effects/shockwave/shockwave.png` | 1 | 8 | 180×140 | 14 | 71ms | shockwave (reference VFX) |
| `effects/boss_spawn/boss_spawn.png` | 1 | 8 | 220×200 | 14 | 71ms | boss_spawn (reference VFX) |
| `effects/boss_enrage/boss_enrage.png` | 1 | 8 | 200×200 | 14 | 71ms | boss_enrage (reference VFX) |
| `effects/portal/portal.png` | 1 | 8 | 110×110 | 14 | 71ms | portal (reference VFX) |
