# Code Map

自動產生，勿手改：`python3 tools/gen_code_map.py`（G1 會檢查是否過期）。
格式：`名稱:行號`。cn=class_name、sig=signal、const、cls=內部 class、fn=函式。只列頂層宣告。

## godot/alpha_v0_1/scripts/box_stack.gd (26)
const: Tuning:3 Vox:4
fn: setup:9 _process:13 _draw:17

## godot/alpha_v0_1/scripts/cashier.gd (55)
const: Tuning:3
fn: set_facing:14 front_customer:19 ready_customer:25 enqueue:34 dequeue:40 slot_position:44 back_position:48 _process:52

## godot/alpha_v0_1/scripts/clerk.gd (257)
const: Tuning:4 UiFont:5 Vox:6
fn: setup:22 _physics_process:48 _tick_cashier:60 _tick_restock:82 _find_job:125 _missing_sku:167 _skus_on_shelves:179 _reserved_by_others:190 _clear_plan:214 _drop_box:219 _follow:230 _clear_path:255

## godot/alpha_v0_1/scripts/clock_face.gd (23)
fn: _process:6 _draw:10

## godot/alpha_v0_1/scripts/command_prompt.gd (46)
const: Tuning:3
fn: _process:11 _draw:16 _draw_arrow:35

## godot/alpha_v0_1/scripts/customer.gd (610)
const: Tuning:3 UiFont:4 Vox:5
fn: setup:42 add_dirt:55 enter_dirt:59 exit_dirt:65 on_dirt:70 _dirt_dissat_rate:80 _dirt_mood:88 cart_total:101 begin_paying:108 cancel_pay:114 finish_paid:120 occupies_store:125 is_active_thief:129 in_fight:133 _reg:137 is_at_register:143 _physics_process:155 _tick_seek:222 _take_current:252 _after_think:273 _lord_pull:290 grab_items:298 _tick_raid:305 _end_raid:319 _join_register:329 _tick_queue:339 _queue_index_guess:357 _follow_to:365 _clear_route:402 _leave:409 begin_fight:425 take_hit:435 drop_loot_and_leave:441 escape_with_loot:453 dash_knock_away:461 _tick_flee:479 _roll_list:488 _build_visual:511 _refresh_labels:569

## godot/alpha_v0_1/scripts/demo.gd (1000)
const: Tuning:4 StateScript:5 PlayerScript:6 RestockScript:7 ShelfScript:8 Fundraise:9 DirtScript:10 DroppedBoxScript:11 CashierScript:12 CustomerScript:13 ClerkScript:14 PathfinderScript:15 PrepScript:16 UiFont:17 Vox:18
fn: _ready:60 _begin_day:69 _clear_world:146 _build_furniture:170 _spawn_clerks:201 note_clean:213 yes_my_lord_on:217 release_player_checkout:221 nearest_stocked_shelf:226 cast_fundraise:241 sellable:256 customer_list_bounds:260 queue_dissat_blocked:264 soothe_all:268 pick_register:279 restock_for:292 sync_stock:299 _unhandled_input:307 _return_to_prep:326 asking_early_close:336 _consider_early_close:340 _restocks_cleared:350 _registers_idle:368 _show_early_dialog:375 _early_choice:431 _paint_early_focus:442 _style_early_btn:447 _early_input:458 _confirm_early_close:493 _decline_early_close:503 _hide_early_dialog:510 world_delta:516 customer_move_mult:524 _process:530 find_shelf:563 shelf_has:570 take_from_shelf:576 shelf_stand:588 find_path:594 exit_pos:600 door_pos:604 inside_pos:608 guest_count:612 thief_count:623 thieves:631 record_stolen:641 record_caught:648 clock_text:652 phase_text:658 _on_paid:668 skip_operate:673 _finish_day:684 _spawn_customer:705 _spawn_thief:715 _floor:731 _walls_and_door:745 _run_wall:772 _restock:787 _make_shelves:799 _facing:824 _make_shelf:836 _make_cashier:859 _try_spawn_dirt:871 _blocked_rect:887 _spawn_dirt:902 _on_dirt_gone:912 _add_interactable:917 _remove_interactable:924 spawn_dropped_box:930 _make_player:939 _solid:961 _fit_body:975 _caption:990

## godot/alpha_v0_1/scripts/dirt.gd (102)
const: Tuning:3 UiFont:4 Vox:5
cls: StickHint:88
fn: setup:18 type_name:31 diss_per_sec:35 set_cleaning:39 _build:47 _on_enter:78 _on_exit:83

## godot/alpha_v0_1/scripts/dropped_box.gd (38)
const: Tuning:3 UiFont:4 Vox:5
fn: setup:12 take_all:34

## godot/alpha_v0_1/scripts/fundraise.gd (81)
const: Customer:4
fn: choose:7 _eligible:20 _queued:27 _half:32 _ahead:58 _same_rank:68 _cart_n:72 _value:76 _anger:80

## godot/alpha_v0_1/scripts/game_state.gd (651)
const: Tuning:4 Skills:5 CELL:7 WAGE:8 XP_CLOSE:9 XP_SERVE:10 XP_CATCH:11 XP_CLEAN:12 SCALE_MAX:13 SCALE_COST:14 SCALE_NEED_LV:15 HIRE_CAP:16 FURNITURE:18
fn: apply_scenario:63 _grant_initial_goods:85 _scenario_new:91 _scenario_mid:107 _scenario_late:135 _place:172 xp_to_next:177 _xp_need:183 spend_point:197 reset_stats:211 _add_stat:219 _stat_value:229 _base_value:236 sku_unlocked:243 develop:247 buy_stock:267 consume_box:280 furniture_unlocked:287 buy_furniture:291 unplaced:304 placed_count:308 footprint:316 door_cells:324 can_place:333 place_item:355 move_item:363 remove_at:378 item_at:383 area_cap:392 set_grid:397 expand:410 cashier_count:426 open_blockers:432 shelf_capacity:441 _furn_category:447 _has_matching_pair:457 hire_limit:475 hire:479 fire:488 cycle_role:493 cycle_register:499 equip:506 unequip:530 cost_sum:535 loadout:544 ult_skill:554 has_flag:561 thief_spawn_rate:568 begin_day:575 settle:584 developed_of:610 guest_cap:618 spawn_every:622 customer_list_min:626 customer_list_max:630 dirt_spawn_sec:634 thief_spawn_first:638 thief_spawn_sec:642 sellable:646

## godot/alpha_v0_1/scripts/hud.gd (220)
const: Tuning:3 Skills:4 UiFont:5
fn: setup:32 _apply_cjk_fonts:54 show_closeout:72 _process:81 _build_skip:88 _on_skip_operate:116 _on_log:121 _on_skill_cast:130 _refresh_left:142 _skill_cd_text:155 _refresh:175

## godot/alpha_v0_1/scripts/inventory.gd (64)
const: Tuning:3
fn: count:8 is_empty:12 can_take_box:16 take_box:20 trailing_run:27 remove_trailing:39 grouped:44 boxes:54

## godot/alpha_v0_1/scripts/loading_circle.gd (22)
fn: _process:7 _draw:12

## godot/alpha_v0_1/scripts/pathfinder.gd (86)
const: CELL:4 PAD:5
fn: setup:11 find_path:27 _mark_rect:38 _world_to_cell:53 _open_cell:60 _is_open:80

## godot/alpha_v0_1/scripts/player.gd (1521)
sig: stats_changed:13 log_line:14 paid:15 skill_cast:16
const: Tuning:3 Skills:4 InventoryScript:5 CircleScript:6 BoxStackScript:7 Vox:8 PromptScript:9 MenuScript:10 UiFont:11
fn: _ready:78 _loadout:94 _skill_at:100 _ult_sk:107 _stat_base:113 _has_flag:131 _refresh_passive_checkout:135 bind_visuals:142 add_dirt:147 enter_dirt:151 exit_dirt:157 on_dirt:162 _prune_dirt:167 _has_dirt_type:176 _ability_mult:184 _agi_now:188 _str_now:192 _int_now:196 stamina_max_now:200 carry_boxes:204 carry_cap:215 move_speed_rate:219 restock_seconds_now:230 checkout_seconds_now:248 cd_left:263 buff_left:267 store_status_text:271 role_status_text:284 set_hold:304 move_state:352 speed_mult:378 _shelving:390 _cleaning:394 _in_dir_mode:398 _input:408 _on_key_event:415 _on_pad_button:450 _tick_cancel_hold:485 _round_active:495 _asking_early:503 _discard_top_box:508 _cancel_input:522 _physics_process:538 _enqueue_cust_speed:583 _customer_move_kind:588 _customer_move_mult_now:607 _world_clock_now:638 _cust_move_pct:666 _tick_buffs:675 _wiggle_axis:694 _move_axis:701 _key_move_axis:710 _pad_analog_axis:717 _pad_move_axis:729 _poll_stick_cardinal:746 _tick_move:766 _try_dash:794 _tick_dash:808 _can_slip:823 _begin_slip:831 _tick_slip:841 _drop_top_box:854 _tick_status:865 _regen:880 _update_target:889 _tick_action:926 _begin_fight:955 _tick_fight:974 _fight_tap:985 _fight_win:993 _fight_fail:1003 _end_fight:1018 _try_dash_thief:1027 _tick_sku_pick:1045 _release_restock_interact:1054 _abort_restock_pick:1072 _try_pickup:1079 _tick_restock:1094 _tick_clean:1122 _tick_drop:1155 _clear_clean_hint:1172 _tick_cashier:1182 _ensure_seq:1204 _try_dir:1217 _try_command:1238 _finish_checkout:1257 _spawn_dollar:1271 _dir_from_key:1284 _on_skill_hold:1297 _close_skill_hold:1312 _on_ult_hold:1319 _try_ult_dir:1353 _cast_slot:1370 release_checkout:1400 _lord_seconds:1410 _cast_ultimate:1420 _play_zoom:1453 _reset_hold:1464 _handle_hotkeys:1481 _update_visuals:1497

## godot/alpha_v0_1/scripts/prep_menu.gd (1549)
sig: start_day:16
const: Tuning:4 Skills:5 UiFont:6 StateScript:7 PREP_TITLE:9 PREP_INFO:10 PREP_LIST:11 PREP_HINT:12 PREP_BTN:13 PREP_NUM:14
cls: GridView:1493
fn: setup:74 _build:82 _build_dialog:168 _show_page:212 _refresh:233 _pair:302 _header:308 _home_info:316 _add:322 _fill_stats:327 _add_stat_row:339 _on_stat_pressed:349 _on_stat_reset:359 _on_stat_back:368 _fill_skills:374 _fill_stock:392 _build_qty:412 _qty_figure:443 _qty_button:466 _on_qty_pressed:473 _qty_apply:480 _fill_furn:499 _fill_expand:511 _fill_layout:522 _build_size:539 _add_size_row:548 _on_size_pressed:558 _nudge_grid:567 _fill_clerks:593 _fill_confirm:607 _select_row:615 _on_click:622 _on_back_button:631 _try_back_click:637 _on_list_gui_input:652 _activate:675 _fill_skill_pick:784 _kind_label:813 _locked_sku_body:825 _popup_locked_furn:829 _funds_line:834 _ask_develop:838 _ask_buy:853 _ask_furniture:866 _ask_expand:879 _try_hire:896 _run_pending:915 _popup_info:952 _popup_confirm:956 _open_dialog:960 _paint_dialog:983 _close_dialog:988 _on_dlg_yes:1001 _on_dlg_no:1012 _dialog_accept:1018 _dialog_move:1027 _unhandled_input:1037 _dialog_key:1071 _dialog_joy:1086 _process:1101 _key:1152 _move:1170 _move_qty:1197 _move_stats:1215 _move_layout:1228 _rotate:1259 _back:1270 _input:1292 _press_layout:1312 _release_layout:1347 _track_drag:1391 _cancel_drag:1401 _to_local:1410 _cell_of:1414 _row_at:1419 try_place:1426 _clear:1442 _name_label:1449 _step_button:1460 _bare_button:1467 _paint_btn:1479 _cell_px:1547

## godot/alpha_v0_1/scripts/preview.gd (116)
const: Vox:4
fn: _ready:13 _add_stage:58 _add_camera:83 _process:91 _place_camera:95 _unhandled_input:104

## godot/alpha_v0_1/scripts/restock_point.gd (182)
const: Tuning:3 UiFont:4 Vox:5
cls: ListOverlay:19
fn: setup:35 skus:48 selected_sku:55 cycle:62 set_highlight:72 begin_pick:81 move_pick:90 commit_pick:98 abort_pick:109 take_box:118 pull_stock:131 remaining:140 _draw_sku_list:144 _refresh:171

## godot/alpha_v0_1/scripts/shelf.gd (90)
const: Tuning:3 Vox:4
fn: can_accept:18 add_items:26 take_all:37 take_one:49 has_sku:60 stand_position:64 _refresh:68

## godot/alpha_v0_1/scripts/skill_menu.gd (57)
const: Skills:4 UiFont:5
fn: set_slots:13 _process:24 _draw:30 _draw_slot:42

## godot/alpha_v0_1/scripts/skills.gd (142)
const: HOLD_MENU_SEC:4 ACTIVE_DURATION:5 ACTIVE_CD:6 ULT_DURATION:7 ULT_CD:8 RESTOCK_CIRCLE_LV1:11 RESTOCK_CIRCLE_LV2:12 DIR_UP:14 DIR_DOWN:15 DIR_LEFT:16 DIR_RIGHT:17 EQUIPPED:20 ULTIMATE:67 DIR_TO_SLOT:80 ACTIVES:108 PASSIVES:117 ULTS:128
fn: slot:83 is_active:89 by_id:93 catalog:100 restock_circle_mult:135

## godot/alpha_v0_1/scripts/touch_pad.gd (240)
sig: stick_changed:5 hold_changed:6
const: UiFont:8
fn: _ready:23 _rebuild:29 _metrics:42 _build:54 _circle_panel:105 _face_btn:123 _btn_style:146 _emit_hold:160 _to_stick_local:164 _input:168 _apply_stick:221 _reset_stick:236

## godot/alpha_v0_1/scripts/tuning.gd (306)
const: STR:4 AGI:5 INT:6 CAT_DRY:8 CAT_FROZEN:9 CAT_ICE:10 DRY_SKUS:12 FROZEN_SKUS:13 ICE_SKUS:14 SELLABLE_SKUS:15 SKU_NAME:17 SKU_COLOR:22 SKU_PRICE:33 SKU_COST:38 SKU_DEVELOP:43 SKU_UNLOCK_LV:49 BOX_SIZE:55 SHELF_CAP:56 RESTOCK_BOXES:57 STR_EFFECT_CAP:58 BODY_LENGTH:62 WALK_SPEED:63 PLAYER_MOVE_MULT:64 AGI_MOVE_REF:65 AGI_EFFECT_CAP:66 RUN_SPEED_MULT:67 DASH_DISTANCE:68 DASH_TIME:69 RUN_HOLD_THRESHOLD:70 DROP_HOLD_SEC:72 STAMINA_PER_STR:73 RUN_STAMINA_PER_SEC:74 DASH_STAMINA_COST:75 STAMINA_REGEN_PER_SEC:76 STAMINA_REGEN_DELAY:77 OVERWEIGHT_AT_CAP_MULT:78 OVERWEIGHT_OVER_CAP_MULT:79 DIRT_MULT:80 DIRT_TRASH:81 DIRT_PUDDLE:82 DIRT_VOMIT:83 DIRT_SIZE:84 DIRT_START_COUNT:85 DIRT_CAP:86 DIRT_SPAWN_SEC:87 TRASH_STAMINA_PER_SEC:88 DISSAT_DIRT_TRASH:89 DISSAT_DIRT_PUDDLE:90 DISSAT_DIRT_VOMIT:91 SLIP_BODY_LENGTHS:92 SLIP_TIME:93 STUN_SEC:94 SICK_SEC:95 SICK_ABILITY_MULT:96 CLEAN_WIGGLE_PER_SEC:97 THIEF_CAP:98 THIEF_SPAWN_FIRST:99 THIEF_SPAWN_SEC:100 THIEF_LIST_MIN:101 THIEF_LIST_MAX:102 FIGHT_SEC:103 FIGHT_DOWN_SEC:104 FIGHT_ZOOM:105 HIT_AT_10:106 HIT_AT_50:107 DASH_HIT_RANGE:108 SPEED_MAX_MULT:109 SPEED_FLOOR:110 CAMERA_ZOOM:112 INTERACT_RANGE:113 FACE_DOT:114 SKU_PICK_HOLD:115 RESTOCK_SECONDS_AT_10:116 RESTOCK_SECONDS_AT_50:117 CLEAN_SECONDS_AT_10:118 CLEAN_SECONDS_AT_50:119 CHECKOUT_SECONDS_AT_10:120 CHECKOUT_SECONDS_AT_50:121 CD_RATE_AT_10:122 CD_RATE_AT_50:123 INT_EFFECT_CAP:124 RESTOCK_REAL_SEC:126 OPEN_REAL_SEC:127 GAME_START_HOUR:128 OPEN_HOUR:129 CLOSE_HOUR:130 CUSTOMER_AGI:132 CUSTOMER_SPAWN_MIN:133 CUSTOMER_SPAWN_MAX:134 CUSTOMER_CAP:135 LIST_MIN:136 LIST_MAX:137 LIST_HARD_MAX:138 LINGER_SEC:139 THINK_SEC:140 DISSAT_MAX:141 DISSAT_MISS:142 DISSAT_QUEUE_PER_SEC:143 DISSAT_DIRT_PER_SEC:144 CUSTOMER_ARRIVE_DIST:145 CUSTOMER_SHELF_REACH:146 LAYER_WALLS:147 LAYER_FURNITURE:148 LAYER_CUSTOMERS:149
fn: agi_mult:152 str_for_effects:156 stamina_max:160 dash_charges_from_str:164 run_seconds_from_str:168 carry_boxes_from_str:172 carry_items_from_str:176 agi_for_effects:180 _agi_circle_seconds:184 restock_seconds:189 clean_seconds:193 int_for_effects:197 checkout_seconds:201 cd_rate:206 cd_seconds:211 sku_name:215 sku_price:219 category_of:223 skus_for:233 command_count:241 hit_damage:253 dirt_type_name:258 dirt_color:269 dirt_dissat:280 random_dirt_type:291 dir_name:296

## godot/alpha_v0_1/scripts/ui_font.gd (44)
const: FACE:5 BODY:7 TITLE:8 WORLD:9 BUTTON:10 HUGE:11
fn: font:14 fit:18 px:25 px_btn:32 apply_label:37 apply_button:42

## godot/alpha_v0_1/scripts/vox_mesh.gd (91)
const: VOXEL_METERS:5 _FACE_SHADE:7
fn: load_mesh:17 _chunk:46 _build:55 _quad:87

## godot/alpha_v0_1/scripts/voxel_sprite.gd (71)
const: _DIR:5
fn: k_from_rot:10 k_from_facing:22 sprite:28 apply:36 fit:49 texture:56 _key:60 _meta:67

## godot/demo_v0_1/scripts/box_stack.gd (27)
const: Tuning:3 InventoryScript:4
fn: setup:9 _process:13 _draw:17

## godot/demo_v0_1/scripts/demo.gd (185)
const: Tuning:5 PlayerScript:6 RestockScript:7 ShelfScript:8 DirtScript:9 FLOOR_SIZE:11 FLOOR_ORIGIN:12
fn: _ready:15 _floor:38 _walls:61 _checkout_prop:71 _restock:77 _shelves:89 _dirt:107 _player:127 _solid:153 _fit_body:159 _caption:177

## godot/demo_v0_1/scripts/dirt.gd (20)
fn: _ready:4 _on_enter:13 _on_exit:18

## godot/demo_v0_1/scripts/hud.gd (71)
const: Tuning:3
fn: setup:19 _on_log:30 _refresh:39

## godot/demo_v0_1/scripts/inventory.gd (69)
const: Tuning:4
fn: count:9 is_empty:13 can_take_box:17 space:21 take_box:25 trailing_run:32 remove_trailing:44 grouped:49 boxes:59

## godot/demo_v0_1/scripts/loading_circle.gd (22)
fn: _process:7 _draw:12

## godot/demo_v0_1/scripts/player.gd (319)
sig: stats_changed:8 log_line:9
const: Tuning:3 InventoryScript:4 CircleScript:5 BoxStackScript:6
fn: _ready:34 bind_visuals:46 add_dirt:51 on_dirt:55 move_state:59 speed_mult:69 _unhandled_input:81 _physics_process:104 _move_axis:123 _tick_move:133 _try_dash:157 _tick_dash:171 _regen:182 _update_target:191 _tick_action:214 _try_pickup:227 _tick_restock:243 _complete_restock:266 _reset_hold:273 _handle_hotkeys:280 _pulse_pickup:299 _update_visuals:307

## godot/demo_v0_1/scripts/restock_point.gd (44)
const: Tuning:3
fn: selected_sku:12 cycle:16 set_highlight:21 take_box:26 remaining:35 _refresh:39

## godot/demo_v0_1/scripts/shelf.gd (42)
const: Tuning:3
fn: can_accept:14 add_items:20 _refresh:31

## godot/demo_v0_1/scripts/tuning.gd (57)
const: STR:5 AGI:6 INT:7 SKUS:9 SKU_NAME:10 SKU_COLOR:11 BOX_SIZE:17 SHELF_COUNT:18 SHELF_CAP:19 RESTOCK_BOXES:20 CARRY_CAP:21 WALK_SPEED:23 RUN_SPEED_MULT:24 DASH_DISTANCE:25 DASH_TIME:26 RUN_HOLD_THRESHOLD:27 STAMINA_MAX:28 RUN_STAMINA_PER_SEC:29 DASH_STAMINA_COST:30 STAMINA_REGEN_PER_SEC:31 STAMINA_REGEN_DELAY:32 OVERWEIGHT_AT_CAP_MULT:33 OVERWEIGHT_OVER_CAP_MULT:34 DIRT_MULT:35 SPEED_MAX_MULT:36 SPEED_FLOOR:37 INTERACT_RANGE:39 FACE_DOT:40 RESTOCK_SECONDS_AT_10:41
fn: agi_mult:44 stamina_max:48 restock_seconds:52 sku_name:56

## godot/demo_v0_2/scripts/box_stack.gd (26)
const: Tuning:3
fn: setup:8 _process:12 _draw:16

## godot/demo_v0_2/scripts/cashier.gd (48)
const: Tuning:3
fn: front_customer:12 ready_customer:18 enqueue:27 dequeue:33 slot_position:37 back_position:41 _process:45

## godot/demo_v0_2/scripts/clock_face.gd (23)
fn: _process:6 _draw:10

## godot/demo_v0_2/scripts/command_prompt.gd (46)
const: Tuning:3
fn: _process:11 _draw:16 _draw_arrow:35

## godot/demo_v0_2/scripts/customer.gd (312)
const: Tuning:3
fn: setup:28 add_dirt:39 on_dirt:43 cart_total:47 begin_paying:54 cancel_pay:60 finish_paid:66 occupies_store:71 is_at_register:75 _physics_process:86 _tick_seek:127 _take_current:150 _after_think:170 _tick_queue:184 _queue_index_guess:196 _follow_to:201 _clear_route:234 _leave:241 _roll_list:257 _build_visual:266 _refresh_labels:299

## godot/demo_v0_2/scripts/demo.gd (334)
const: Tuning:4 PlayerScript:5 RestockScript:6 ShelfScript:7 DirtScript:8 CashierScript:9 CustomerScript:10 PathfinderScript:11 FLOOR_SIZE:13 FLOOR_ORIGIN:14
fn: _ready:32 _process:66 find_shelf:88 shelf_has:95 take_from_shelf:101 shelf_stand:113 find_path:119 exit_pos:125 door_pos:129 inside_pos:133 guest_count:137 clock_text:148 phase_text:154 _on_paid:164 _spawn_customer:169 _floor:177 _walls_and_door:190 _restock:204 _make_shelves:215 _make_cashier:240 _dirt:251 _make_player:271 _solid:297 _fit_body:304 _caption:324

## godot/demo_v0_2/scripts/dirt.gd (22)
const: Tuning:3
fn: _ready:6 _on_enter:15 _on_exit:20

## godot/demo_v0_2/scripts/hud.gd (100)
const: Tuning:3
fn: setup:27 show_closeout:40 _process:47 _on_log:51 _refresh_left:60 _refresh:72

## godot/demo_v0_2/scripts/inventory.gd (64)
const: Tuning:3
fn: count:8 is_empty:12 can_take_box:16 take_box:20 trailing_run:27 remove_trailing:39 grouped:44 boxes:54

## godot/demo_v0_2/scripts/loading_circle.gd (22)
fn: _process:7 _draw:12

## godot/demo_v0_2/scripts/pathfinder.gd (86)
const: CELL:4 PAD:5
fn: setup:11 find_path:27 _mark_rect:38 _world_to_cell:53 _open_cell:60 _is_open:80

## godot/demo_v0_2/scripts/player.gd (439)
sig: stats_changed:9 log_line:10 paid:11
const: Tuning:3 InventoryScript:4 CircleScript:5 BoxStackScript:6 PromptScript:7
fn: _ready:41 bind_visuals:54 add_dirt:59 on_dirt:63 move_state:67 speed_mult:79 _unhandled_input:91 _physics_process:122 _move_axis:144 _tick_move:156 _try_dash:180 _tick_dash:194 _regen:205 _update_target:214 _tick_action:242 _try_pickup:257 _tick_restock:272 _tick_cashier:296 _ensure_seq:318 _try_command:331 _finish_checkout:350 _spawn_dollar:364 _dir_from_key:377 _reset_hold:390 _handle_hotkeys:406 _update_visuals:425

## godot/demo_v0_2/scripts/restock_point.gd (59)
const: Tuning:3
fn: setup:13 skus:21 selected_sku:25 cycle:30 set_highlight:35 take_box:40 remaining:49 _refresh:53

## godot/demo_v0_2/scripts/shelf.gd (62)
const: Tuning:3
fn: can_accept:14 add_items:22 take_one:33 has_sku:44 stand_position:48 _refresh:53

## godot/demo_v0_2/scripts/tuning.gd (148)
const: STR:4 AGI:5 INT:6 CAT_DRY:8 CAT_FROZEN:9 DRY_SKUS:11 FROZEN_SKUS:12 SELLABLE_SKUS:13 SKU_NAME:15 SKU_COLOR:19 SKU_PRICE:27 SKU_COST:31 BOX_SIZE:36 SHELF_CAP:37 RESTOCK_BOXES:38 CARRY_CAP:39 WALK_SPEED:41 RUN_SPEED_MULT:42 DASH_DISTANCE:43 DASH_TIME:44 RUN_HOLD_THRESHOLD:45 STAMINA_MAX:46 RUN_STAMINA_PER_SEC:47 DASH_STAMINA_COST:48 STAMINA_REGEN_PER_SEC:49 STAMINA_REGEN_DELAY:50 OVERWEIGHT_AT_CAP_MULT:51 OVERWEIGHT_OVER_CAP_MULT:52 DIRT_MULT:53 SPEED_MAX_MULT:54 SPEED_FLOOR:55 INTERACT_RANGE:57 FACE_DOT:58 RESTOCK_SECONDS_AT_10:59 CHECKOUT_SECONDS_AT_10:60 RESTOCK_REAL_SEC:62 OPEN_REAL_SEC:63 GAME_START_HOUR:64 OPEN_HOUR:65 CLOSE_HOUR:66 CUSTOMER_AGI:68 CUSTOMER_SPAWN_MIN:69 CUSTOMER_SPAWN_MAX:70 CUSTOMER_CAP:71 LIST_MIN:72 LIST_MAX:73 LIST_HARD_MAX:74 LINGER_SEC:75 THINK_SEC:76 DISSAT_MAX:77 DISSAT_MISS:78 DISSAT_QUEUE_PER_SEC:79 DISSAT_DIRT_PER_SEC:80 CUSTOMER_ARRIVE_DIST:81 CUSTOMER_SHELF_REACH:82 LAYER_WALLS:83 LAYER_FURNITURE:84 LAYER_CUSTOMERS:85
fn: agi_mult:88 stamina_max:92 restock_seconds:96 checkout_seconds:100 sku_name:104 sku_price:108 category_of:112 skus_for:120 command_count:126 dir_name:138

## godot/demo_v0_3/scripts/box_stack.gd (26)
const: Tuning:3
fn: setup:8 _process:12 _draw:16

## godot/demo_v0_3/scripts/cashier.gd (48)
const: Tuning:3
fn: front_customer:12 ready_customer:18 enqueue:27 dequeue:33 slot_position:37 back_position:41 _process:45

## godot/demo_v0_3/scripts/clock_face.gd (23)
fn: _process:6 _draw:10

## godot/demo_v0_3/scripts/command_prompt.gd (46)
const: Tuning:3
fn: _process:11 _draw:16 _draw_arrow:35

## godot/demo_v0_3/scripts/customer.gd (327)
const: Tuning:3 UiFont:4
fn: setup:29 add_dirt:40 on_dirt:44 cart_total:48 begin_paying:55 cancel_pay:61 finish_paid:67 occupies_store:72 is_at_register:76 _physics_process:87 _tick_seek:129 _take_current:152 _after_think:172 _tick_queue:186 _queue_index_guess:198 _follow_to:203 _clear_route:240 _leave:247 _roll_list:263 _build_visual:272 _refresh_labels:310

## godot/demo_v0_3/scripts/demo.gd (352)
const: Tuning:4 PlayerScript:5 RestockScript:6 ShelfScript:7 DirtScript:8 CashierScript:9 CustomerScript:10 PathfinderScript:11 UiFont:12 FLOOR_SIZE:14 FLOOR_ORIGIN:15
fn: _ready:33 world_delta:72 customer_move_mult:78 _process:84 find_shelf:106 shelf_has:113 take_from_shelf:119 shelf_stand:131 find_path:137 exit_pos:143 door_pos:147 inside_pos:151 guest_count:155 clock_text:166 phase_text:172 _on_paid:182 _spawn_customer:187 _floor:195 _walls_and_door:208 _restock:222 _make_shelves:233 _make_cashier:258 _dirt:269 _make_player:289 _solid:315 _fit_body:322 _caption:342

## godot/demo_v0_3/scripts/dirt.gd (22)
const: Tuning:3
fn: _ready:6 _on_enter:15 _on_exit:20

## godot/demo_v0_3/scripts/hud.gd (162)
const: Tuning:3 Skills:4 UiFont:5
fn: setup:31 _apply_cjk_fonts:52 show_closeout:70 _process:77 _on_log:81 _on_skill_cast:90 _refresh_left:102 _skill_cd_text:115 _refresh:131

## godot/demo_v0_3/scripts/inventory.gd (64)
const: Tuning:3
fn: count:8 is_empty:12 can_take_box:16 take_box:20 trailing_run:27 remove_trailing:39 grouped:44 boxes:54

## godot/demo_v0_3/scripts/loading_circle.gd (22)
fn: _process:7 _draw:12

## godot/demo_v0_3/scripts/pathfinder.gd (86)
const: CELL:4 PAD:5
fn: setup:11 find_path:27 _mark_rect:38 _world_to_cell:53 _open_cell:60 _is_open:80

## godot/demo_v0_3/scripts/player.gd (1006)
sig: stats_changed:12 log_line:13 paid:14 skill_cast:15
const: Tuning:3 Skills:4 InventoryScript:5 CircleScript:6 BoxStackScript:7 PromptScript:8 MenuScript:9 UiFont:10
fn: _ready:64 bind_visuals:82 add_dirt:87 on_dirt:91 carry_boxes:95 carry_cap:102 move_speed_rate:106 restock_seconds_now:117 checkout_seconds_now:134 cd_left:148 buff_left:152 store_status_text:156 role_status_text:167 set_hold:181 move_state:216 speed_mult:234 _shelving:246 _in_dir_mode:250 _input:260 _on_key_event:267 _on_pad_button:298 _cancel_input:329 _physics_process:345 _enqueue_cust_speed:380 _customer_move_kind:385 _customer_move_mult_now:404 _world_clock_now:435 _cust_move_pct:463 _tick_buffs:472 _move_axis:491 _key_move_axis:500 _pad_analog_axis:507 _pad_move_axis:519 _poll_stick_cardinal:536 _tick_move:556 _try_dash:580 _tick_dash:594 _regen:604 _update_target:613 _tick_action:644 _tick_sku_pick:659 _release_restock_interact:668 _abort_restock_pick:686 _try_pickup:693 _tick_restock:708 _tick_cashier:736 _ensure_seq:758 _try_dir:771 _try_command:792 _finish_checkout:811 _spawn_dollar:825 _dir_from_key:838 _on_skill_hold:851 _close_skill_hold:863 _on_ult_hold:870 _try_ult_dir:896 _cast_slot:913 _cast_ultimate:933 _play_zoom:945 _reset_hold:956 _handle_hotkeys:972 _update_visuals:988

## godot/demo_v0_3/scripts/restock_point.gd (152)
const: Tuning:3 UiFont:4
cls: ListOverlay:18
fn: setup:34 skus:49 selected_sku:53 cycle:58 set_highlight:66 begin_pick:71 move_pick:80 commit_pick:86 abort_pick:97 take_box:106 remaining:115 _draw_sku_list:119 _refresh:146

## godot/demo_v0_3/scripts/shelf.gd (62)
const: Tuning:3
fn: can_accept:14 add_items:22 take_one:33 has_sku:44 stand_position:48 _refresh:53

## godot/demo_v0_3/scripts/skill_menu.gd (57)
const: Skills:4 UiFont:5
fn: set_slots:13 _process:24 _draw:30 _draw_slot:42

## godot/demo_v0_3/scripts/skills.gd (100)
const: HOLD_MENU_SEC:4 ACTIVE_DURATION:5 ACTIVE_CD:6 ULT_DURATION:7 ULT_CD:8 RESTOCK_CIRCLE_LV1:11 RESTOCK_CIRCLE_LV2:12 DIR_UP:14 DIR_DOWN:15 DIR_LEFT:16 DIR_RIGHT:17 EQUIPPED:20 ULTIMATE:67 DIR_TO_SLOT:80
fn: slot:83 is_active:89 restock_circle_mult:93

## godot/demo_v0_3/scripts/touch_pad.gd (240)
sig: stick_changed:5 hold_changed:6
const: UiFont:8
fn: _ready:23 _rebuild:29 _metrics:42 _build:54 _circle_panel:105 _face_btn:123 _btn_style:146 _emit_hold:160 _to_stick_local:164 _input:168 _apply_stick:221 _reset_stick:236

## godot/demo_v0_3/scripts/tuning.gd (208)
const: STR:4 AGI:5 INT:6 CAT_DRY:8 CAT_FROZEN:9 DRY_SKUS:11 FROZEN_SKUS:12 SELLABLE_SKUS:13 SKU_NAME:15 SKU_COLOR:19 SKU_PRICE:27 SKU_COST:31 BOX_SIZE:36 SHELF_CAP:37 RESTOCK_BOXES:38 STR_EFFECT_CAP:39 BODY_LENGTH:42 WALK_SPEED:43 AGI_MOVE_REF:44 AGI_EFFECT_CAP:45 RUN_SPEED_MULT:46 DASH_DISTANCE:47 DASH_TIME:48 RUN_HOLD_THRESHOLD:49 STAMINA_PER_STR:50 RUN_STAMINA_PER_SEC:51 DASH_STAMINA_COST:52 STAMINA_REGEN_PER_SEC:53 STAMINA_REGEN_DELAY:54 OVERWEIGHT_AT_CAP_MULT:55 OVERWEIGHT_OVER_CAP_MULT:56 DIRT_MULT:57 SPEED_MAX_MULT:58 SPEED_FLOOR:59 CAMERA_ZOOM:61 INTERACT_RANGE:62 FACE_DOT:63 SKU_PICK_HOLD:64 RESTOCK_SECONDS_AT_10:65 RESTOCK_SECONDS_AT_50:66 CLEAN_SECONDS_AT_10:67 CLEAN_SECONDS_AT_50:68 CHECKOUT_SECONDS_AT_10:69 CHECKOUT_SECONDS_AT_50:70 CD_RATE_AT_10:71 CD_RATE_AT_50:72 INT_EFFECT_CAP:73 RESTOCK_REAL_SEC:75 OPEN_REAL_SEC:76 GAME_START_HOUR:77 OPEN_HOUR:78 CLOSE_HOUR:79 CUSTOMER_AGI:81 CUSTOMER_SPAWN_MIN:82 CUSTOMER_SPAWN_MAX:83 CUSTOMER_CAP:84 LIST_MIN:85 LIST_MAX:86 LIST_HARD_MAX:87 LINGER_SEC:88 THINK_SEC:89 DISSAT_MAX:90 DISSAT_MISS:91 DISSAT_QUEUE_PER_SEC:92 DISSAT_DIRT_PER_SEC:93 CUSTOMER_ARRIVE_DIST:94 CUSTOMER_SHELF_REACH:95 LAYER_WALLS:96 LAYER_FURNITURE:97 LAYER_CUSTOMERS:98
fn: agi_mult:101 str_for_effects:105 stamina_max:109 dash_charges_from_str:113 run_seconds_from_str:117 carry_boxes_from_str:121 carry_items_from_str:125 agi_for_effects:129 _agi_circle_seconds:133 restock_seconds:138 clean_seconds:142 int_for_effects:146 checkout_seconds:150 cd_rate:155 cd_seconds:160 sku_name:164 sku_price:168 category_of:172 skus_for:180 command_count:186 dir_name:198

## godot/demo_v0_3/scripts/ui_font.gd (44)
const: FACE:5 BODY:7 TITLE:8 WORLD:9 BUTTON:10 HUGE:11
fn: font:14 fit:18 px:25 px_btn:32 apply_label:37 apply_button:42

## godot/demo_v0_31/scripts/box_stack.gd (26)
const: Tuning:3
fn: setup:8 _process:12 _draw:16

## godot/demo_v0_31/scripts/cashier.gd (48)
const: Tuning:3
fn: front_customer:12 ready_customer:18 enqueue:27 dequeue:33 slot_position:37 back_position:41 _process:45

## godot/demo_v0_31/scripts/clock_face.gd (23)
fn: _process:6 _draw:10

## godot/demo_v0_31/scripts/command_prompt.gd (46)
const: Tuning:3
fn: _process:11 _draw:16 _draw_arrow:35

## godot/demo_v0_31/scripts/customer.gd (327)
const: Tuning:3 UiFont:4
fn: setup:29 add_dirt:40 on_dirt:44 cart_total:48 begin_paying:55 cancel_pay:61 finish_paid:67 occupies_store:72 is_at_register:76 _physics_process:87 _tick_seek:129 _take_current:152 _after_think:172 _tick_queue:186 _queue_index_guess:198 _follow_to:203 _clear_route:240 _leave:247 _roll_list:263 _build_visual:272 _refresh_labels:310

## godot/demo_v0_31/scripts/demo.gd (352)
const: Tuning:4 PlayerScript:5 RestockScript:6 ShelfScript:7 DirtScript:8 CashierScript:9 CustomerScript:10 PathfinderScript:11 UiFont:12 FLOOR_SIZE:14 FLOOR_ORIGIN:15
fn: _ready:33 world_delta:72 customer_move_mult:78 _process:84 find_shelf:106 shelf_has:113 take_from_shelf:119 shelf_stand:131 find_path:137 exit_pos:143 door_pos:147 inside_pos:151 guest_count:155 clock_text:166 phase_text:172 _on_paid:182 _spawn_customer:187 _floor:195 _walls_and_door:208 _restock:222 _make_shelves:233 _make_cashier:258 _dirt:269 _make_player:289 _solid:315 _fit_body:322 _caption:342

## godot/demo_v0_31/scripts/dirt.gd (22)
const: Tuning:3
fn: _ready:6 _on_enter:15 _on_exit:20

## godot/demo_v0_31/scripts/hud.gd (162)
const: Tuning:3 Skills:4 UiFont:5
fn: setup:31 _apply_cjk_fonts:52 show_closeout:70 _process:77 _on_log:81 _on_skill_cast:90 _refresh_left:102 _skill_cd_text:115 _refresh:131

## godot/demo_v0_31/scripts/inventory.gd (64)
const: Tuning:3
fn: count:8 is_empty:12 can_take_box:16 take_box:20 trailing_run:27 remove_trailing:39 grouped:44 boxes:54

## godot/demo_v0_31/scripts/loading_circle.gd (22)
fn: _process:7 _draw:12

## godot/demo_v0_31/scripts/pathfinder.gd (86)
const: CELL:4 PAD:5
fn: setup:11 find_path:27 _mark_rect:38 _world_to_cell:53 _open_cell:60 _is_open:80

## godot/demo_v0_31/scripts/player.gd (1006)
sig: stats_changed:12 log_line:13 paid:14 skill_cast:15
const: Tuning:3 Skills:4 InventoryScript:5 CircleScript:6 BoxStackScript:7 PromptScript:8 MenuScript:9 UiFont:10
fn: _ready:64 bind_visuals:82 add_dirt:87 on_dirt:91 carry_boxes:95 carry_cap:102 move_speed_rate:106 restock_seconds_now:117 checkout_seconds_now:134 cd_left:148 buff_left:152 store_status_text:156 role_status_text:167 set_hold:181 move_state:216 speed_mult:234 _shelving:246 _in_dir_mode:250 _input:260 _on_key_event:267 _on_pad_button:298 _cancel_input:329 _physics_process:345 _enqueue_cust_speed:380 _customer_move_kind:385 _customer_move_mult_now:404 _world_clock_now:435 _cust_move_pct:463 _tick_buffs:472 _move_axis:491 _key_move_axis:500 _pad_analog_axis:507 _pad_move_axis:519 _poll_stick_cardinal:536 _tick_move:556 _try_dash:580 _tick_dash:594 _regen:604 _update_target:613 _tick_action:644 _tick_sku_pick:659 _release_restock_interact:668 _abort_restock_pick:686 _try_pickup:693 _tick_restock:708 _tick_cashier:736 _ensure_seq:758 _try_dir:771 _try_command:792 _finish_checkout:811 _spawn_dollar:825 _dir_from_key:838 _on_skill_hold:851 _close_skill_hold:863 _on_ult_hold:870 _try_ult_dir:896 _cast_slot:913 _cast_ultimate:933 _play_zoom:945 _reset_hold:956 _handle_hotkeys:972 _update_visuals:988

## godot/demo_v0_31/scripts/restock_point.gd (152)
const: Tuning:3 UiFont:4
cls: ListOverlay:18
fn: setup:34 skus:49 selected_sku:53 cycle:58 set_highlight:66 begin_pick:71 move_pick:80 commit_pick:86 abort_pick:97 take_box:106 remaining:115 _draw_sku_list:119 _refresh:146

## godot/demo_v0_31/scripts/shelf.gd (62)
const: Tuning:3
fn: can_accept:14 add_items:22 take_one:33 has_sku:44 stand_position:48 _refresh:53

## godot/demo_v0_31/scripts/skill_menu.gd (57)
const: Skills:4 UiFont:5
fn: set_slots:13 _process:24 _draw:30 _draw_slot:42

## godot/demo_v0_31/scripts/skills.gd (100)
const: HOLD_MENU_SEC:4 ACTIVE_DURATION:5 ACTIVE_CD:6 ULT_DURATION:7 ULT_CD:8 RESTOCK_CIRCLE_LV1:11 RESTOCK_CIRCLE_LV2:12 DIR_UP:14 DIR_DOWN:15 DIR_LEFT:16 DIR_RIGHT:17 EQUIPPED:20 ULTIMATE:67 DIR_TO_SLOT:80
fn: slot:83 is_active:89 restock_circle_mult:93

## godot/demo_v0_31/scripts/touch_pad.gd (240)
sig: stick_changed:5 hold_changed:6
const: UiFont:8
fn: _ready:23 _rebuild:29 _metrics:42 _build:54 _circle_panel:105 _face_btn:123 _btn_style:146 _emit_hold:160 _to_stick_local:164 _input:168 _apply_stick:221 _reset_stick:236

## godot/demo_v0_31/scripts/tuning.gd (208)
const: STR:4 AGI:5 INT:6 CAT_DRY:8 CAT_FROZEN:9 DRY_SKUS:11 FROZEN_SKUS:12 SELLABLE_SKUS:13 SKU_NAME:15 SKU_COLOR:19 SKU_PRICE:27 SKU_COST:31 BOX_SIZE:36 SHELF_CAP:37 RESTOCK_BOXES:38 STR_EFFECT_CAP:39 BODY_LENGTH:42 WALK_SPEED:43 AGI_MOVE_REF:44 AGI_EFFECT_CAP:45 RUN_SPEED_MULT:46 DASH_DISTANCE:47 DASH_TIME:48 RUN_HOLD_THRESHOLD:49 STAMINA_PER_STR:50 RUN_STAMINA_PER_SEC:51 DASH_STAMINA_COST:52 STAMINA_REGEN_PER_SEC:53 STAMINA_REGEN_DELAY:54 OVERWEIGHT_AT_CAP_MULT:55 OVERWEIGHT_OVER_CAP_MULT:56 DIRT_MULT:57 SPEED_MAX_MULT:58 SPEED_FLOOR:59 CAMERA_ZOOM:61 INTERACT_RANGE:62 FACE_DOT:63 SKU_PICK_HOLD:64 RESTOCK_SECONDS_AT_10:65 RESTOCK_SECONDS_AT_50:66 CLEAN_SECONDS_AT_10:67 CLEAN_SECONDS_AT_50:68 CHECKOUT_SECONDS_AT_10:69 CHECKOUT_SECONDS_AT_50:70 CD_RATE_AT_10:71 CD_RATE_AT_50:72 INT_EFFECT_CAP:73 RESTOCK_REAL_SEC:75 OPEN_REAL_SEC:76 GAME_START_HOUR:77 OPEN_HOUR:78 CLOSE_HOUR:79 CUSTOMER_AGI:81 CUSTOMER_SPAWN_MIN:82 CUSTOMER_SPAWN_MAX:83 CUSTOMER_CAP:84 LIST_MIN:85 LIST_MAX:86 LIST_HARD_MAX:87 LINGER_SEC:88 THINK_SEC:89 DISSAT_MAX:90 DISSAT_MISS:91 DISSAT_QUEUE_PER_SEC:92 DISSAT_DIRT_PER_SEC:93 CUSTOMER_ARRIVE_DIST:94 CUSTOMER_SHELF_REACH:95 LAYER_WALLS:96 LAYER_FURNITURE:97 LAYER_CUSTOMERS:98
fn: agi_mult:101 str_for_effects:105 stamina_max:109 dash_charges_from_str:113 run_seconds_from_str:117 carry_boxes_from_str:121 carry_items_from_str:125 agi_for_effects:129 _agi_circle_seconds:133 restock_seconds:138 clean_seconds:142 int_for_effects:146 checkout_seconds:150 cd_rate:155 cd_seconds:160 sku_name:164 sku_price:168 category_of:172 skus_for:180 command_count:186 dir_name:198

## godot/demo_v0_31/scripts/ui_font.gd (44)
const: FACE:5 BODY:7 TITLE:8 WORLD:9 BUTTON:10 HUGE:11
fn: font:14 fit:18 px:25 px_btn:32 apply_label:37 apply_button:42

## godot/demo_v0_4/scripts/box_stack.gd (26)
const: Tuning:3
fn: setup:8 _process:12 _draw:16

## godot/demo_v0_4/scripts/cashier.gd (48)
const: Tuning:3
fn: front_customer:12 ready_customer:18 enqueue:27 dequeue:33 slot_position:37 back_position:41 _process:45

## godot/demo_v0_4/scripts/clock_face.gd (23)
fn: _process:6 _draw:10

## godot/demo_v0_4/scripts/command_prompt.gd (46)
const: Tuning:3
fn: _process:11 _draw:16 _draw_arrow:35

## godot/demo_v0_4/scripts/customer.gd (366)
const: Tuning:3 UiFont:4
fn: setup:30 add_dirt:41 enter_dirt:45 exit_dirt:51 on_dirt:56 _dirt_dissat_rate:66 _dirt_mood:74 cart_total:87 begin_paying:94 cancel_pay:100 finish_paid:106 occupies_store:111 is_at_register:115 _physics_process:126 _tick_seek:168 _take_current:191 _after_think:211 _tick_queue:225 _queue_index_guess:237 _follow_to:242 _clear_route:279 _leave:286 _roll_list:302 _build_visual:311 _refresh_labels:349

## godot/demo_v0_4/scripts/demo.gd (408)
const: Tuning:4 PlayerScript:5 RestockScript:6 ShelfScript:7 DirtScript:8 DroppedBoxScript:9 CashierScript:10 CustomerScript:11 PathfinderScript:12 UiFont:13 FLOOR_SIZE:15 FLOOR_ORIGIN:16
fn: _ready:36 world_delta:75 customer_move_mult:81 _process:87 find_shelf:114 shelf_has:121 take_from_shelf:127 shelf_stand:139 find_path:145 exit_pos:151 door_pos:155 inside_pos:159 guest_count:163 clock_text:174 phase_text:180 _on_paid:190 _spawn_customer:195 _floor:203 _walls_and_door:216 _restock:230 _make_shelves:241 _make_cashier:266 _try_spawn_dirt:277 _blocked_rect:293 _spawn_dirt:308 _on_dirt_gone:318 _add_interactable:323 _remove_interactable:330 spawn_dropped_box:336 _make_player:345 _solid:371 _fit_body:378 _caption:398

## godot/demo_v0_4/scripts/dirt.gd (100)
const: Tuning:3 UiFont:4
cls: StickHint:86
fn: setup:17 type_name:30 diss_per_sec:34 set_cleaning:38 _build:46 _on_enter:76 _on_exit:81

## godot/demo_v0_4/scripts/dropped_box.gd (38)
const: Tuning:3 UiFont:4
fn: setup:11 take_all:34

## godot/demo_v0_4/scripts/hud.gd (166)
const: Tuning:3 Skills:4 UiFont:5
fn: setup:31 _apply_cjk_fonts:52 show_closeout:70 _process:77 _on_log:81 _on_skill_cast:90 _refresh_left:102 _skill_cd_text:115 _refresh:131

## godot/demo_v0_4/scripts/inventory.gd (64)
const: Tuning:3
fn: count:8 is_empty:12 can_take_box:16 take_box:20 trailing_run:27 remove_trailing:39 grouped:44 boxes:54

## godot/demo_v0_4/scripts/loading_circle.gd (22)
fn: _process:7 _draw:12

## godot/demo_v0_4/scripts/pathfinder.gd (86)
const: CELL:4 PAD:5
fn: setup:11 find_path:27 _mark_rect:38 _world_to_cell:53 _open_cell:60 _is_open:80

## godot/demo_v0_4/scripts/player.gd (1228)
sig: stats_changed:12 log_line:13 paid:14 skill_cast:15
const: Tuning:3 Skills:4 InventoryScript:5 CircleScript:6 BoxStackScript:7 PromptScript:8 MenuScript:9 UiFont:10
fn: _ready:70 bind_visuals:88 add_dirt:93 enter_dirt:97 exit_dirt:103 on_dirt:108 _prune_dirt:113 _has_dirt_type:122 _ability_mult:130 _agi_now:134 _str_now:138 _int_now:142 stamina_max_now:146 carry_boxes:150 carry_cap:157 move_speed_rate:161 restock_seconds_now:172 checkout_seconds_now:189 cd_left:203 buff_left:207 store_status_text:211 role_status_text:222 set_hold:240 move_state:275 speed_mult:299 _shelving:311 _cleaning:315 _in_dir_mode:319 _input:329 _on_key_event:336 _on_pad_button:367 _cancel_input:398 _physics_process:414 _enqueue_cust_speed:452 _customer_move_kind:457 _customer_move_mult_now:476 _world_clock_now:507 _cust_move_pct:535 _tick_buffs:544 _wiggle_axis:563 _move_axis:570 _key_move_axis:579 _pad_analog_axis:586 _pad_move_axis:598 _poll_stick_cardinal:615 _tick_move:635 _try_dash:662 _tick_dash:676 _can_slip:690 _begin_slip:698 _tick_slip:707 _drop_top_box:720 _tick_status:731 _regen:746 _update_target:755 _tick_action:788 _tick_sku_pick:812 _release_restock_interact:821 _abort_restock_pick:839 _try_pickup:846 _tick_restock:861 _tick_clean:889 _tick_drop:919 _clear_clean_hint:936 _tick_cashier:946 _ensure_seq:968 _try_dir:981 _try_command:1002 _finish_checkout:1021 _spawn_dollar:1035 _dir_from_key:1048 _on_skill_hold:1061 _close_skill_hold:1076 _on_ult_hold:1083 _try_ult_dir:1112 _cast_slot:1129 _cast_ultimate:1152 _play_zoom:1164 _reset_hold:1175 _handle_hotkeys:1192 _update_visuals:1208

## godot/demo_v0_4/scripts/restock_point.gd (152)
const: Tuning:3 UiFont:4
cls: ListOverlay:18
fn: setup:34 skus:49 selected_sku:53 cycle:58 set_highlight:66 begin_pick:71 move_pick:80 commit_pick:86 abort_pick:97 take_box:106 remaining:115 _draw_sku_list:119 _refresh:146

## godot/demo_v0_4/scripts/shelf.gd (62)
const: Tuning:3
fn: can_accept:14 add_items:22 take_one:33 has_sku:44 stand_position:48 _refresh:53

## godot/demo_v0_4/scripts/skill_menu.gd (57)
const: Skills:4 UiFont:5
fn: set_slots:13 _process:24 _draw:30 _draw_slot:42

## godot/demo_v0_4/scripts/skills.gd (100)
const: HOLD_MENU_SEC:4 ACTIVE_DURATION:5 ACTIVE_CD:6 ULT_DURATION:7 ULT_CD:8 RESTOCK_CIRCLE_LV1:11 RESTOCK_CIRCLE_LV2:12 DIR_UP:14 DIR_DOWN:15 DIR_LEFT:16 DIR_RIGHT:17 EQUIPPED:20 ULTIMATE:67 DIR_TO_SLOT:80
fn: slot:83 is_active:89 restock_circle_mult:93

## godot/demo_v0_4/scripts/touch_pad.gd (240)
sig: stick_changed:5 hold_changed:6
const: UiFont:8
fn: _ready:23 _rebuild:29 _metrics:42 _build:54 _circle_panel:105 _face_btn:123 _btn_style:146 _emit_hold:160 _to_stick_local:164 _input:168 _apply_stick:221 _reset_stick:236

## godot/demo_v0_4/scripts/tuning.gd (263)
const: STR:4 AGI:5 INT:6 CAT_DRY:8 CAT_FROZEN:9 DRY_SKUS:11 FROZEN_SKUS:12 SELLABLE_SKUS:13 SKU_NAME:15 SKU_COLOR:19 SKU_PRICE:27 SKU_COST:31 BOX_SIZE:36 SHELF_CAP:37 RESTOCK_BOXES:38 STR_EFFECT_CAP:39 BODY_LENGTH:42 WALK_SPEED:43 AGI_MOVE_REF:44 AGI_EFFECT_CAP:45 RUN_SPEED_MULT:46 DASH_DISTANCE:47 DASH_TIME:48 RUN_HOLD_THRESHOLD:49 STAMINA_PER_STR:50 RUN_STAMINA_PER_SEC:51 DASH_STAMINA_COST:52 STAMINA_REGEN_PER_SEC:53 STAMINA_REGEN_DELAY:54 OVERWEIGHT_AT_CAP_MULT:55 OVERWEIGHT_OVER_CAP_MULT:56 DIRT_MULT:57 DIRT_TRASH:58 DIRT_PUDDLE:59 DIRT_VOMIT:60 DIRT_SIZE:61 DIRT_START_COUNT:62 DIRT_CAP:63 DIRT_SPAWN_SEC:64 TRASH_STAMINA_PER_SEC:65 DISSAT_DIRT_TRASH:66 DISSAT_DIRT_PUDDLE:67 DISSAT_DIRT_VOMIT:68 SLIP_BODY_LENGTHS:69 SLIP_TIME:70 STUN_SEC:71 SICK_SEC:72 SICK_ABILITY_MULT:73 CLEAN_WIGGLE_PER_SEC:74 SPEED_MAX_MULT:75 SPEED_FLOOR:76 CAMERA_ZOOM:78 INTERACT_RANGE:79 FACE_DOT:80 SKU_PICK_HOLD:81 RESTOCK_SECONDS_AT_10:82 RESTOCK_SECONDS_AT_50:83 CLEAN_SECONDS_AT_10:84 CLEAN_SECONDS_AT_50:85 CHECKOUT_SECONDS_AT_10:86 CHECKOUT_SECONDS_AT_50:87 CD_RATE_AT_10:88 CD_RATE_AT_50:89 INT_EFFECT_CAP:90 RESTOCK_REAL_SEC:92 OPEN_REAL_SEC:93 GAME_START_HOUR:94 OPEN_HOUR:95 CLOSE_HOUR:96 CUSTOMER_AGI:98 CUSTOMER_SPAWN_MIN:99 CUSTOMER_SPAWN_MAX:100 CUSTOMER_CAP:101 LIST_MIN:102 LIST_MAX:103 LIST_HARD_MAX:104 LINGER_SEC:105 THINK_SEC:106 DISSAT_MAX:107 DISSAT_MISS:108 DISSAT_QUEUE_PER_SEC:109 DISSAT_DIRT_PER_SEC:110 CUSTOMER_ARRIVE_DIST:111 CUSTOMER_SHELF_REACH:112 LAYER_WALLS:113 LAYER_FURNITURE:114 LAYER_CUSTOMERS:115
fn: agi_mult:118 str_for_effects:122 stamina_max:126 dash_charges_from_str:130 run_seconds_from_str:134 carry_boxes_from_str:138 carry_items_from_str:142 agi_for_effects:146 _agi_circle_seconds:150 restock_seconds:155 clean_seconds:159 int_for_effects:163 checkout_seconds:167 cd_rate:172 cd_seconds:177 sku_name:181 sku_price:185 category_of:189 skus_for:197 command_count:203 dirt_type_name:215 dirt_color:226 dirt_dissat:237 random_dirt_type:248 dir_name:253

## godot/demo_v0_4/scripts/ui_font.gd (44)
const: FACE:5 BODY:7 TITLE:8 WORLD:9 BUTTON:10 HUGE:11
fn: font:14 fit:18 px:25 px_btn:32 apply_label:37 apply_button:42

## godot/demo_v0_5/scripts/box_stack.gd (26)
const: Tuning:3
fn: setup:8 _process:12 _draw:16

## godot/demo_v0_5/scripts/cashier.gd (48)
const: Tuning:3
fn: front_customer:12 ready_customer:18 enqueue:27 dequeue:33 slot_position:37 back_position:41 _process:45

## godot/demo_v0_5/scripts/clock_face.gd (23)
fn: _process:6 _draw:10

## godot/demo_v0_5/scripts/command_prompt.gd (46)
const: Tuning:3
fn: _process:11 _draw:16 _draw_arrow:35

## godot/demo_v0_5/scripts/customer.gd (509)
const: Tuning:3 UiFont:4
fn: setup:39 add_dirt:52 enter_dirt:56 exit_dirt:62 on_dirt:67 _dirt_dissat_rate:77 _dirt_mood:85 cart_total:98 begin_paying:105 cancel_pay:111 finish_paid:117 occupies_store:122 is_active_thief:126 in_fight:130 is_at_register:134 _physics_process:145 _tick_seek:194 _take_current:221 _after_think:242 _tick_queue:259 _queue_index_guess:271 _follow_to:276 _clear_route:313 _leave:320 begin_fight:336 take_hit:346 drop_loot_and_leave:352 escape_with_loot:364 dash_knock_away:372 _tick_flee:390 _roll_list:399 _build_visual:408 _refresh_labels:475

## godot/demo_v0_5/scripts/demo.gd (458)
const: Tuning:4 PlayerScript:5 RestockScript:6 ShelfScript:7 DirtScript:8 DroppedBoxScript:9 CashierScript:10 CustomerScript:11 PathfinderScript:12 UiFont:13 FLOOR_SIZE:15 FLOOR_ORIGIN:16
fn: _ready:41 world_delta:80 customer_move_mult:86 _process:92 find_shelf:123 shelf_has:130 take_from_shelf:136 shelf_stand:148 find_path:154 exit_pos:160 door_pos:164 inside_pos:168 guest_count:172 thief_count:183 thieves:191 record_stolen:201 record_caught:208 clock_text:212 phase_text:218 _on_paid:228 _spawn_customer:233 _spawn_thief:241 _floor:253 _walls_and_door:266 _restock:280 _make_shelves:291 _make_cashier:316 _try_spawn_dirt:327 _blocked_rect:343 _spawn_dirt:358 _on_dirt_gone:368 _add_interactable:373 _remove_interactable:380 spawn_dropped_box:386 _make_player:395 _solid:421 _fit_body:428 _caption:448

## godot/demo_v0_5/scripts/dirt.gd (100)
const: Tuning:3 UiFont:4
cls: StickHint:86
fn: setup:17 type_name:30 diss_per_sec:34 set_cleaning:38 _build:46 _on_enter:76 _on_exit:81

## godot/demo_v0_5/scripts/dropped_box.gd (38)
const: Tuning:3 UiFont:4
fn: setup:11 take_all:34

## godot/demo_v0_5/scripts/hud.gd (170)
const: Tuning:3 Skills:4 UiFont:5
fn: setup:31 _apply_cjk_fonts:52 show_closeout:70 _process:79 _on_log:83 _on_skill_cast:92 _refresh_left:104 _skill_cd_text:117 _refresh:133

## godot/demo_v0_5/scripts/inventory.gd (64)
const: Tuning:3
fn: count:8 is_empty:12 can_take_box:16 take_box:20 trailing_run:27 remove_trailing:39 grouped:44 boxes:54

## godot/demo_v0_5/scripts/loading_circle.gd (22)
fn: _process:7 _draw:12

## godot/demo_v0_5/scripts/pathfinder.gd (86)
const: CELL:4 PAD:5
fn: setup:11 find_path:27 _mark_rect:38 _world_to_cell:53 _open_cell:60 _is_open:80

## godot/demo_v0_5/scripts/player.gd (1348)
sig: stats_changed:12 log_line:13 paid:14 skill_cast:15
const: Tuning:3 Skills:4 InventoryScript:5 CircleScript:6 BoxStackScript:7 PromptScript:8 MenuScript:9 UiFont:10
fn: _ready:73 bind_visuals:91 add_dirt:96 enter_dirt:100 exit_dirt:106 on_dirt:111 _prune_dirt:116 _has_dirt_type:125 _ability_mult:133 _agi_now:137 _str_now:141 _int_now:145 stamina_max_now:149 carry_boxes:153 carry_cap:160 move_speed_rate:164 restock_seconds_now:175 checkout_seconds_now:192 cd_left:206 buff_left:210 store_status_text:214 role_status_text:225 set_hold:245 move_state:288 speed_mult:314 _shelving:326 _cleaning:330 _in_dir_mode:334 _input:344 _on_key_event:351 _on_pad_button:382 _cancel_input:413 _physics_process:429 _enqueue_cust_speed:469 _customer_move_kind:474 _customer_move_mult_now:493 _world_clock_now:524 _cust_move_pct:552 _tick_buffs:561 _wiggle_axis:580 _move_axis:587 _key_move_axis:596 _pad_analog_axis:603 _pad_move_axis:615 _poll_stick_cardinal:632 _tick_move:652 _try_dash:679 _tick_dash:693 _can_slip:708 _begin_slip:716 _tick_slip:726 _drop_top_box:739 _tick_status:750 _regen:765 _update_target:774 _tick_action:811 _begin_fight:840 _tick_fight:859 _fight_tap:870 _fight_win:878 _fight_fail:888 _end_fight:903 _try_dash_thief:912 _tick_sku_pick:930 _release_restock_interact:939 _abort_restock_pick:957 _try_pickup:964 _tick_restock:979 _tick_clean:1007 _tick_drop:1037 _clear_clean_hint:1054 _tick_cashier:1064 _ensure_seq:1086 _try_dir:1099 _try_command:1120 _finish_checkout:1139 _spawn_dollar:1153 _dir_from_key:1166 _on_skill_hold:1179 _close_skill_hold:1194 _on_ult_hold:1201 _try_ult_dir:1230 _cast_slot:1247 _cast_ultimate:1270 _play_zoom:1282 _reset_hold:1293 _handle_hotkeys:1310 _update_visuals:1326

## godot/demo_v0_5/scripts/restock_point.gd (152)
const: Tuning:3 UiFont:4
cls: ListOverlay:18
fn: setup:34 skus:49 selected_sku:53 cycle:58 set_highlight:66 begin_pick:71 move_pick:80 commit_pick:86 abort_pick:97 take_box:106 remaining:115 _draw_sku_list:119 _refresh:146

## godot/demo_v0_5/scripts/shelf.gd (62)
const: Tuning:3
fn: can_accept:14 add_items:22 take_one:33 has_sku:44 stand_position:48 _refresh:53

## godot/demo_v0_5/scripts/skill_menu.gd (57)
const: Skills:4 UiFont:5
fn: set_slots:13 _process:24 _draw:30 _draw_slot:42

## godot/demo_v0_5/scripts/skills.gd (100)
const: HOLD_MENU_SEC:4 ACTIVE_DURATION:5 ACTIVE_CD:6 ULT_DURATION:7 ULT_CD:8 RESTOCK_CIRCLE_LV1:11 RESTOCK_CIRCLE_LV2:12 DIR_UP:14 DIR_DOWN:15 DIR_LEFT:16 DIR_RIGHT:17 EQUIPPED:20 ULTIMATE:67 DIR_TO_SLOT:80
fn: slot:83 is_active:89 restock_circle_mult:93

## godot/demo_v0_5/scripts/touch_pad.gd (240)
sig: stick_changed:5 hold_changed:6
const: UiFont:8
fn: _ready:23 _rebuild:29 _metrics:42 _build:54 _circle_panel:105 _face_btn:123 _btn_style:146 _emit_hold:160 _to_stick_local:164 _input:168 _apply_stick:221 _reset_stick:236

## godot/demo_v0_5/scripts/tuning.gd (279)
const: STR:4 AGI:5 INT:6 CAT_DRY:8 CAT_FROZEN:9 DRY_SKUS:11 FROZEN_SKUS:12 SELLABLE_SKUS:13 SKU_NAME:15 SKU_COLOR:19 SKU_PRICE:27 SKU_COST:31 BOX_SIZE:36 SHELF_CAP:37 RESTOCK_BOXES:38 STR_EFFECT_CAP:39 BODY_LENGTH:42 WALK_SPEED:43 AGI_MOVE_REF:44 AGI_EFFECT_CAP:45 RUN_SPEED_MULT:46 DASH_DISTANCE:47 DASH_TIME:48 RUN_HOLD_THRESHOLD:49 STAMINA_PER_STR:50 RUN_STAMINA_PER_SEC:51 DASH_STAMINA_COST:52 STAMINA_REGEN_PER_SEC:53 STAMINA_REGEN_DELAY:54 OVERWEIGHT_AT_CAP_MULT:55 OVERWEIGHT_OVER_CAP_MULT:56 DIRT_MULT:57 DIRT_TRASH:58 DIRT_PUDDLE:59 DIRT_VOMIT:60 DIRT_SIZE:61 DIRT_START_COUNT:62 DIRT_CAP:63 DIRT_SPAWN_SEC:64 TRASH_STAMINA_PER_SEC:65 DISSAT_DIRT_TRASH:66 DISSAT_DIRT_PUDDLE:67 DISSAT_DIRT_VOMIT:68 SLIP_BODY_LENGTHS:69 SLIP_TIME:70 STUN_SEC:71 SICK_SEC:72 SICK_ABILITY_MULT:73 CLEAN_WIGGLE_PER_SEC:74 THIEF_CAP:75 THIEF_SPAWN_FIRST:76 THIEF_SPAWN_SEC:77 THIEF_LIST_MIN:78 THIEF_LIST_MAX:79 FIGHT_SEC:80 FIGHT_DOWN_SEC:81 FIGHT_ZOOM:82 HIT_AT_10:83 HIT_AT_50:84 DASH_HIT_RANGE:85 SPEED_MAX_MULT:86 SPEED_FLOOR:87 CAMERA_ZOOM:89 INTERACT_RANGE:90 FACE_DOT:91 SKU_PICK_HOLD:92 RESTOCK_SECONDS_AT_10:93 RESTOCK_SECONDS_AT_50:94 CLEAN_SECONDS_AT_10:95 CLEAN_SECONDS_AT_50:96 CHECKOUT_SECONDS_AT_10:97 CHECKOUT_SECONDS_AT_50:98 CD_RATE_AT_10:99 CD_RATE_AT_50:100 INT_EFFECT_CAP:101 RESTOCK_REAL_SEC:103 OPEN_REAL_SEC:104 GAME_START_HOUR:105 OPEN_HOUR:106 CLOSE_HOUR:107 CUSTOMER_AGI:109 CUSTOMER_SPAWN_MIN:110 CUSTOMER_SPAWN_MAX:111 CUSTOMER_CAP:112 LIST_MIN:113 LIST_MAX:114 LIST_HARD_MAX:115 LINGER_SEC:116 THINK_SEC:117 DISSAT_MAX:118 DISSAT_MISS:119 DISSAT_QUEUE_PER_SEC:120 DISSAT_DIRT_PER_SEC:121 CUSTOMER_ARRIVE_DIST:122 CUSTOMER_SHELF_REACH:123 LAYER_WALLS:124 LAYER_FURNITURE:125 LAYER_CUSTOMERS:126
fn: agi_mult:129 str_for_effects:133 stamina_max:137 dash_charges_from_str:141 run_seconds_from_str:145 carry_boxes_from_str:149 carry_items_from_str:153 agi_for_effects:157 _agi_circle_seconds:161 restock_seconds:166 clean_seconds:170 int_for_effects:174 checkout_seconds:178 cd_rate:183 cd_seconds:188 sku_name:192 sku_price:196 category_of:200 skus_for:208 command_count:214 hit_damage:226 dirt_type_name:231 dirt_color:242 dirt_dissat:253 random_dirt_type:264 dir_name:269

## godot/demo_v0_5/scripts/ui_font.gd (44)
const: FACE:5 BODY:7 TITLE:8 WORLD:9 BUTTON:10 HUGE:11
fn: font:14 fit:18 px:25 px_btn:32 apply_label:37 apply_button:42

## godot/demo_v0_6/scripts/box_stack.gd (26)
const: Tuning:3
fn: setup:8 _process:12 _draw:16

## godot/demo_v0_6/scripts/cashier.gd (55)
const: Tuning:3
fn: set_facing:14 front_customer:19 ready_customer:25 enqueue:34 dequeue:40 slot_position:44 back_position:48 _process:52

## godot/demo_v0_6/scripts/clerk.gd (254)
const: Tuning:4 UiFont:5
fn: setup:20 _physics_process:47 _tick_cashier:59 _tick_restock:81 _find_job:124 _missing_sku:166 _skus_on_shelves:178 _reserved_by_others:189 _clear_plan:213 _drop_box:218 _follow:229 _clear_path:252

## godot/demo_v0_6/scripts/clock_face.gd (23)
fn: _process:6 _draw:10

## godot/demo_v0_6/scripts/command_prompt.gd (46)
const: Tuning:3
fn: _process:11 _draw:16 _draw_arrow:35

## godot/demo_v0_6/scripts/customer.gd (614)
const: Tuning:3 UiFont:4
fn: setup:41 add_dirt:54 enter_dirt:58 exit_dirt:64 on_dirt:69 _dirt_dissat_rate:79 _dirt_mood:87 cart_total:100 begin_paying:107 cancel_pay:113 finish_paid:119 occupies_store:124 is_active_thief:128 in_fight:132 _reg:136 is_at_register:142 _physics_process:154 _tick_seek:221 _take_current:251 _after_think:272 _lord_pull:289 grab_items:297 _tick_raid:304 _end_raid:318 _join_register:328 _tick_queue:338 _queue_index_guess:356 _follow_to:364 _clear_route:401 _leave:408 begin_fight:424 take_hit:434 drop_loot_and_leave:440 escape_with_loot:452 dash_knock_away:460 _tick_flee:478 _roll_list:487 _build_visual:510 _refresh_labels:577

## godot/demo_v0_6/scripts/demo.gd (975)
const: Tuning:4 StateScript:5 PlayerScript:6 RestockScript:7 ShelfScript:8 Fundraise:9 DirtScript:10 DroppedBoxScript:11 CashierScript:12 CustomerScript:13 ClerkScript:14 PathfinderScript:15 PrepScript:16 UiFont:17
fn: _ready:59 _begin_day:68 _clear_world:143 _build_furniture:167 _spawn_clerks:198 note_clean:210 yes_my_lord_on:214 release_player_checkout:218 nearest_stocked_shelf:223 cast_fundraise:238 sellable:253 customer_list_bounds:257 queue_dissat_blocked:261 soothe_all:265 pick_register:276 restock_for:289 sync_stock:296 _unhandled_input:304 _return_to_prep:323 asking_early_close:333 _consider_early_close:337 _restocks_cleared:347 _registers_idle:365 _show_early_dialog:372 _early_choice:428 _paint_early_focus:439 _style_early_btn:444 _early_input:455 _confirm_early_close:490 _decline_early_close:500 _hide_early_dialog:507 world_delta:513 customer_move_mult:521 _process:527 find_shelf:560 shelf_has:567 take_from_shelf:573 shelf_stand:585 find_path:591 exit_pos:597 door_pos:601 inside_pos:605 guest_count:609 thief_count:620 thieves:628 record_stolen:638 record_caught:645 clock_text:649 phase_text:655 _on_paid:665 skip_operate:670 _finish_day:681 _spawn_customer:702 _spawn_thief:712 _floor:728 _walls_and_door:741 _restock:755 _make_shelves:767 _facing:792 _make_shelf:804 _make_cashier:832 _try_spawn_dirt:844 _blocked_rect:860 _spawn_dirt:875 _on_dirt_gone:885 _add_interactable:890 _remove_interactable:897 spawn_dropped_box:903 _make_player:912 _solid:938 _fit_body:945 _caption:965

## godot/demo_v0_6/scripts/dirt.gd (100)
const: Tuning:3 UiFont:4
cls: StickHint:86
fn: setup:17 type_name:30 diss_per_sec:34 set_cleaning:38 _build:46 _on_enter:76 _on_exit:81

## godot/demo_v0_6/scripts/dropped_box.gd (38)
const: Tuning:3 UiFont:4
fn: setup:11 take_all:34

## godot/demo_v0_6/scripts/fundraise.gd (81)
const: Customer:4
fn: choose:7 _eligible:20 _queued:27 _half:32 _ahead:58 _same_rank:68 _cart_n:72 _value:76 _anger:80

## godot/demo_v0_6/scripts/game_state.gd (651)
const: Tuning:4 Skills:5 CELL:7 WAGE:8 XP_CLOSE:9 XP_SERVE:10 XP_CATCH:11 XP_CLEAN:12 SCALE_MAX:13 SCALE_COST:14 SCALE_NEED_LV:15 HIRE_CAP:16 FURNITURE:18
fn: apply_scenario:63 _grant_initial_goods:85 _scenario_new:91 _scenario_mid:107 _scenario_late:135 _place:172 xp_to_next:177 _xp_need:183 spend_point:197 reset_stats:211 _add_stat:219 _stat_value:229 _base_value:236 sku_unlocked:243 develop:247 buy_stock:267 consume_box:280 furniture_unlocked:287 buy_furniture:291 unplaced:304 placed_count:308 footprint:316 door_cells:324 can_place:333 place_item:355 move_item:363 remove_at:378 item_at:383 area_cap:392 set_grid:397 expand:410 cashier_count:426 open_blockers:432 shelf_capacity:441 _furn_category:447 _has_matching_pair:457 hire_limit:475 hire:479 fire:488 cycle_role:493 cycle_register:499 equip:506 unequip:530 cost_sum:535 loadout:544 ult_skill:554 has_flag:561 thief_spawn_rate:568 begin_day:575 settle:584 developed_of:610 guest_cap:618 spawn_every:622 customer_list_min:626 customer_list_max:630 dirt_spawn_sec:634 thief_spawn_first:638 thief_spawn_sec:642 sellable:646

## godot/demo_v0_6/scripts/hud.gd (220)
const: Tuning:3 Skills:4 UiFont:5
fn: setup:32 _apply_cjk_fonts:54 show_closeout:72 _process:81 _build_skip:88 _on_skip_operate:116 _on_log:121 _on_skill_cast:130 _refresh_left:142 _skill_cd_text:155 _refresh:175

## godot/demo_v0_6/scripts/inventory.gd (64)
const: Tuning:3
fn: count:8 is_empty:12 can_take_box:16 take_box:20 trailing_run:27 remove_trailing:39 grouped:44 boxes:54

## godot/demo_v0_6/scripts/loading_circle.gd (22)
fn: _process:7 _draw:12

## godot/demo_v0_6/scripts/pathfinder.gd (86)
const: CELL:4 PAD:5
fn: setup:11 find_path:27 _mark_rect:38 _world_to_cell:53 _open_cell:60 _is_open:80

## godot/demo_v0_6/scripts/player.gd (1517)
sig: stats_changed:12 log_line:13 paid:14 skill_cast:15
const: Tuning:3 Skills:4 InventoryScript:5 CircleScript:6 BoxStackScript:7 PromptScript:8 MenuScript:9 UiFont:10
fn: _ready:77 _loadout:93 _skill_at:99 _ult_sk:106 _stat_base:112 _has_flag:130 _refresh_passive_checkout:134 bind_visuals:141 add_dirt:146 enter_dirt:150 exit_dirt:156 on_dirt:161 _prune_dirt:166 _has_dirt_type:175 _ability_mult:183 _agi_now:187 _str_now:191 _int_now:195 stamina_max_now:199 carry_boxes:203 carry_cap:214 move_speed_rate:218 restock_seconds_now:229 checkout_seconds_now:247 cd_left:262 buff_left:266 store_status_text:270 role_status_text:283 set_hold:303 move_state:351 speed_mult:377 _shelving:389 _cleaning:393 _in_dir_mode:397 _input:407 _on_key_event:414 _on_pad_button:449 _tick_cancel_hold:484 _round_active:494 _asking_early:502 _discard_top_box:507 _cancel_input:521 _physics_process:537 _enqueue_cust_speed:582 _customer_move_kind:587 _customer_move_mult_now:606 _world_clock_now:637 _cust_move_pct:665 _tick_buffs:674 _wiggle_axis:693 _move_axis:700 _key_move_axis:709 _pad_analog_axis:716 _pad_move_axis:728 _poll_stick_cardinal:745 _tick_move:765 _try_dash:792 _tick_dash:806 _can_slip:821 _begin_slip:829 _tick_slip:839 _drop_top_box:852 _tick_status:863 _regen:878 _update_target:887 _tick_action:924 _begin_fight:953 _tick_fight:972 _fight_tap:983 _fight_win:991 _fight_fail:1001 _end_fight:1016 _try_dash_thief:1025 _tick_sku_pick:1043 _release_restock_interact:1052 _abort_restock_pick:1070 _try_pickup:1077 _tick_restock:1092 _tick_clean:1120 _tick_drop:1153 _clear_clean_hint:1170 _tick_cashier:1180 _ensure_seq:1202 _try_dir:1215 _try_command:1236 _finish_checkout:1255 _spawn_dollar:1269 _dir_from_key:1282 _on_skill_hold:1295 _close_skill_hold:1310 _on_ult_hold:1317 _try_ult_dir:1351 _cast_slot:1368 release_checkout:1398 _lord_seconds:1408 _cast_ultimate:1418 _play_zoom:1451 _reset_hold:1462 _handle_hotkeys:1479 _update_visuals:1495

## godot/demo_v0_6/scripts/prep_menu.gd (1549)
sig: start_day:16
const: Tuning:4 Skills:5 UiFont:6 StateScript:7 PREP_TITLE:9 PREP_INFO:10 PREP_LIST:11 PREP_HINT:12 PREP_BTN:13 PREP_NUM:14
cls: GridView:1493
fn: setup:74 _build:82 _build_dialog:168 _show_page:212 _refresh:233 _pair:302 _header:308 _home_info:316 _add:322 _fill_stats:327 _add_stat_row:339 _on_stat_pressed:349 _on_stat_reset:359 _on_stat_back:368 _fill_skills:374 _fill_stock:392 _build_qty:412 _qty_figure:443 _qty_button:466 _on_qty_pressed:473 _qty_apply:480 _fill_furn:499 _fill_expand:511 _fill_layout:522 _build_size:539 _add_size_row:548 _on_size_pressed:558 _nudge_grid:567 _fill_clerks:593 _fill_confirm:607 _select_row:615 _on_click:622 _on_back_button:631 _try_back_click:637 _on_list_gui_input:652 _activate:675 _fill_skill_pick:784 _kind_label:813 _locked_sku_body:825 _popup_locked_furn:829 _funds_line:834 _ask_develop:838 _ask_buy:853 _ask_furniture:866 _ask_expand:879 _try_hire:896 _run_pending:915 _popup_info:952 _popup_confirm:956 _open_dialog:960 _paint_dialog:983 _close_dialog:988 _on_dlg_yes:1001 _on_dlg_no:1012 _dialog_accept:1018 _dialog_move:1027 _unhandled_input:1037 _dialog_key:1071 _dialog_joy:1086 _process:1101 _key:1152 _move:1170 _move_qty:1197 _move_stats:1215 _move_layout:1228 _rotate:1259 _back:1270 _input:1292 _press_layout:1312 _release_layout:1347 _track_drag:1391 _cancel_drag:1401 _to_local:1410 _cell_of:1414 _row_at:1419 try_place:1426 _clear:1442 _name_label:1449 _step_button:1460 _bare_button:1467 _paint_btn:1479 _cell_px:1547

## godot/demo_v0_6/scripts/restock_point.gd (183)
const: Tuning:3 UiFont:4
cls: ListOverlay:18
fn: setup:34 skus:47 selected_sku:54 cycle:61 set_highlight:71 begin_pick:80 move_pick:89 commit_pick:97 abort_pick:108 take_box:117 pull_stock:130 remaining:139 _draw_sku_list:143 _refresh:170

## godot/demo_v0_6/scripts/shelf.gd (83)
const: Tuning:3
fn: can_accept:16 add_items:24 take_all:35 take_one:47 has_sku:58 stand_position:62 _refresh:66

## godot/demo_v0_6/scripts/skill_menu.gd (57)
const: Skills:4 UiFont:5
fn: set_slots:13 _process:24 _draw:30 _draw_slot:42

## godot/demo_v0_6/scripts/skills.gd (142)
const: HOLD_MENU_SEC:4 ACTIVE_DURATION:5 ACTIVE_CD:6 ULT_DURATION:7 ULT_CD:8 RESTOCK_CIRCLE_LV1:11 RESTOCK_CIRCLE_LV2:12 DIR_UP:14 DIR_DOWN:15 DIR_LEFT:16 DIR_RIGHT:17 EQUIPPED:20 ULTIMATE:67 DIR_TO_SLOT:80 ACTIVES:108 PASSIVES:117 ULTS:128
fn: slot:83 is_active:89 by_id:93 catalog:100 restock_circle_mult:135

## godot/demo_v0_6/scripts/touch_pad.gd (240)
sig: stick_changed:5 hold_changed:6
const: UiFont:8
fn: _ready:23 _rebuild:29 _metrics:42 _build:54 _circle_panel:105 _face_btn:123 _btn_style:146 _emit_hold:160 _to_stick_local:164 _input:168 _apply_stick:221 _reset_stick:236

## godot/demo_v0_6/scripts/tuning.gd (304)
const: STR:4 AGI:5 INT:6 CAT_DRY:8 CAT_FROZEN:9 CAT_ICE:10 DRY_SKUS:12 FROZEN_SKUS:13 ICE_SKUS:14 SELLABLE_SKUS:15 SKU_NAME:17 SKU_COLOR:22 SKU_PRICE:33 SKU_COST:38 SKU_DEVELOP:43 SKU_UNLOCK_LV:49 BOX_SIZE:55 SHELF_CAP:56 RESTOCK_BOXES:57 STR_EFFECT_CAP:58 BODY_LENGTH:61 WALK_SPEED:62 AGI_MOVE_REF:63 AGI_EFFECT_CAP:64 RUN_SPEED_MULT:65 DASH_DISTANCE:66 DASH_TIME:67 RUN_HOLD_THRESHOLD:68 DROP_HOLD_SEC:70 STAMINA_PER_STR:71 RUN_STAMINA_PER_SEC:72 DASH_STAMINA_COST:73 STAMINA_REGEN_PER_SEC:74 STAMINA_REGEN_DELAY:75 OVERWEIGHT_AT_CAP_MULT:76 OVERWEIGHT_OVER_CAP_MULT:77 DIRT_MULT:78 DIRT_TRASH:79 DIRT_PUDDLE:80 DIRT_VOMIT:81 DIRT_SIZE:82 DIRT_START_COUNT:83 DIRT_CAP:84 DIRT_SPAWN_SEC:85 TRASH_STAMINA_PER_SEC:86 DISSAT_DIRT_TRASH:87 DISSAT_DIRT_PUDDLE:88 DISSAT_DIRT_VOMIT:89 SLIP_BODY_LENGTHS:90 SLIP_TIME:91 STUN_SEC:92 SICK_SEC:93 SICK_ABILITY_MULT:94 CLEAN_WIGGLE_PER_SEC:95 THIEF_CAP:96 THIEF_SPAWN_FIRST:97 THIEF_SPAWN_SEC:98 THIEF_LIST_MIN:99 THIEF_LIST_MAX:100 FIGHT_SEC:101 FIGHT_DOWN_SEC:102 FIGHT_ZOOM:103 HIT_AT_10:104 HIT_AT_50:105 DASH_HIT_RANGE:106 SPEED_MAX_MULT:107 SPEED_FLOOR:108 CAMERA_ZOOM:110 INTERACT_RANGE:111 FACE_DOT:112 SKU_PICK_HOLD:113 RESTOCK_SECONDS_AT_10:114 RESTOCK_SECONDS_AT_50:115 CLEAN_SECONDS_AT_10:116 CLEAN_SECONDS_AT_50:117 CHECKOUT_SECONDS_AT_10:118 CHECKOUT_SECONDS_AT_50:119 CD_RATE_AT_10:120 CD_RATE_AT_50:121 INT_EFFECT_CAP:122 RESTOCK_REAL_SEC:124 OPEN_REAL_SEC:125 GAME_START_HOUR:126 OPEN_HOUR:127 CLOSE_HOUR:128 CUSTOMER_AGI:130 CUSTOMER_SPAWN_MIN:131 CUSTOMER_SPAWN_MAX:132 CUSTOMER_CAP:133 LIST_MIN:134 LIST_MAX:135 LIST_HARD_MAX:136 LINGER_SEC:137 THINK_SEC:138 DISSAT_MAX:139 DISSAT_MISS:140 DISSAT_QUEUE_PER_SEC:141 DISSAT_DIRT_PER_SEC:142 CUSTOMER_ARRIVE_DIST:143 CUSTOMER_SHELF_REACH:144 LAYER_WALLS:145 LAYER_FURNITURE:146 LAYER_CUSTOMERS:147
fn: agi_mult:150 str_for_effects:154 stamina_max:158 dash_charges_from_str:162 run_seconds_from_str:166 carry_boxes_from_str:170 carry_items_from_str:174 agi_for_effects:178 _agi_circle_seconds:182 restock_seconds:187 clean_seconds:191 int_for_effects:195 checkout_seconds:199 cd_rate:204 cd_seconds:209 sku_name:213 sku_price:217 category_of:221 skus_for:231 command_count:239 hit_damage:251 dirt_type_name:256 dirt_color:267 dirt_dissat:278 random_dirt_type:289 dir_name:294

## godot/demo_v0_6/scripts/ui_font.gd (44)
const: FACE:5 BODY:7 TITLE:8 WORLD:9 BUTTON:10 HUGE:11
fn: font:14 fit:18 px:25 px_btn:32 apply_label:37 apply_button:42

## godot/game/addons/godotsteam/editor/updating.gd (128)
sig: close_updater:4
const: TEMP_FILE:6
fn: _ready:20 _process:26 _connect_signals:32 _on_cancel_pressed:37 _on_download_request_completed:43 _on_install_pressed:62 restart_post_update:91 _begin_update:99 _clear_interface:118 _set_defaults:123

## godot/game/addons/godotsteam/godotsteam_plugin.gd (104)
cn: GodotSteamPlugin:2
const: CHECK_UPDATES_SETTING:5 UPDATING:6
fn: _enable_plugin:16 _disable_plugin:20 _enter_tree:25 _exit_tree:31 add_project_settings:36 remove_update_menu:50 check_for_updates:56 convert_version:67 _on_http_request_completed:71 _on_close_updater:91 _on_update_pressed:96

## godot/game/scripts/bag_menu.gd (104)
const: OpsItemIcons:6 OpsItems:7 UiFont:8 AIM_CANCEL:10 OUTER_R:11 SLOT_R:12 CANCEL_R:13 DEADZONE:14 _VIS:23
fn: set_bag:31 set_aim:39 aim_from_stick:48 _process:57 _draw:63 _draw_cancel:71 _draw_slot:81

## godot/game/scripts/bgm_bus.gd (361)
const: VOLUME_STEP:7 FADE_SEC:8 DEFAULT_VOL_DB:10 SETTINGS_PATH:11 SETTINGS_SECTION:12 SETTINGS_MUTED:13 SETTINGS_VOLUME:14 TRACK_PREP:16 TRACK_OP:17 TRACK_ELITE:18 TRACK_BOSS:19 BGM_DIR:20 AUTOLOAD_PATH:21
fn: bus:25 _ready:51 set_muted:64 is_muted:82 toggle_muted:86 get_volume:91 set_volume:96 nudge_volume:103 volume_percent:108 play_prep:112 play_operation:120 enter_elite:128 exit_elite_if_clear:140 enter_boss:151 stop:161 current_theme:169 set_suspended:173 play_override:188 clear_override:203 _with_loop:220 preview_volume:245 _switch_to:267 _start_track:276 _kill_fade:306 _apply_bus:312 _load_settings:323 _save_settings:332 _preload_all:340 _load_one:349

## godot/game/scripts/box_faceplate.gd (137)
const: Tuning:6 Vox:7 SkuIcons:8 HELD_ICON_PX:10 FLOOR_ICON_PX:11 PLATE_SCALE:12 PLATE_COLOR:13 PLATE_EDGE:14 CARTON_TINT_LERP:16 HELD_CARTON_SIZE:17 HELD_OFFSET:18
fn: carton_tint:23 draw_carton_face:29 attach_carton_face:49 ensure_held_carton:75 sync_held_carton:95 _plate_texture:117

## godot/game/scripts/box_stack.gd (127)
const: Tuning:3 Vox:4 BoxFaceplate:5 FOCUS_SCALE:8 FOCUS_BOUNCE_PX:10 FOCUS_BOUNCE_HZ:11
fn: setup:17 _on_inv_changed:28 _process:32 _layout_boxes:43 _focus_bounce_y:68 _draw_box_at:74 _draw:99

## godot/game/scripts/calm_zone.gd (136)
const: Skills:4 EFFECT_DURATION:6 FLAG_DURATION:7
fn: _ready:20 _physics_process:38 _make_smile_flag:81

## godot/game/scripts/cannon_shot.gd (30)
fn: _ready:7 _process:10 _resolve:17

## godot/game/scripts/cannon_visual.gd (90)
const: BoxFaceplate:4 TOP_FACE_POS:6 TOP_ICON_PX:7
fn: _tone:19 _poly:24 _ready:31 set_ammo:67 fire:82

## godot/game/scripts/carry_menu.gd (120)
const: SkuIcons:5 UiFont:6 AIM_CANCEL:8 OUTER_R:9 SLOT_R:10 CANCEL_R:11 DEADZONE:12 MAX_SLOTS:13
fn: set_groups:21 set_aim:31 aim_from_stick:40 _angle_dist:57 _slot_pos:64 _process:71 _draw:77 _draw_cancel:86 _draw_slot:96

## godot/game/scripts/cashier.gd (198)
const: Tuning:3
fn: set_facing:28 front_customer:33 ready_customer:39 enqueue:48 dequeue:55 queue_index_of:65 slot_position:69 _compact_queue_stands:73 back_position:92 _refresh_label:96 _ready:118 activate_self_checkout:122 operator_checkout:137 _clear_self_customer:142 clear_self_checkout:147 _physics_process:153 _tick_self_checkout:166

## godot/game/scripts/clerk.gd (772)
const: Tuning:6 UiFont:7 Vox:8 BoxFaceplate:9 REGULAR_ROLE_ANIMS:34
fn: is_net_puppet:62 apply_net_pose:66 setup:76 setup_elite:94 _finish_setup:124 _has_role:160 _is_multi:166 _work_agi:170 _restock_need_sec:174 _clean_need_sec:179 _role_label:183 refresh_dev_labels:199 _physics_process:207 _tick_multi:248 _tick_security:302 _tick_security_patrol:313 _tick_security_chase:325 _ensure_patrol_pts:338 _nearest_catchable_thief:354 _chase_target_valid:370 _try_catch_thief:387 _tick_cleaner:406 _tick_cleaner_approach:418 _tick_cleaner_scrub:434 _nearest_cleanable_dirt:458 _clean_target_valid:474 _abort_clean_target:491 _tick_cashier:501 _tick_restock:531 _find_job:594 _missing_sku:636 _skus_on_shelves:650 _reserved_by_others:661 _clear_plan:687 _drop_box:692 _refresh_held_carton:704 _follow:708 _can_anim:743 _sync_visual:752 _clear_path:770

## godot/game/scripts/clock_face.gd (27)
fn: _draw:14

## godot/game/scripts/command_prompt.gd (46)
const: Tuning:3
fn: _process:11 _draw:16 _draw_arrow:35

## godot/game/scripts/controls.gd (659)
const: HOLD_OPEN_SEC:8 MOVE_DEADZONE:10 JOY_ALL_DEVICES:13 MOVE_UP:16 MOVE_DOWN:17 MOVE_LEFT:18 MOVE_RIGHT:19 INTERACT:20 CANCEL:21 DASH:22 SKILL:23 BAG_MENU:25 CARRY_MENU:27 ULT:28 SKILL_2:30 SKILL_3:31 SKILL_HOT_1:32 SKILL_HOT_2:33 SKILL_HOT_3:34 SKILL_HOT_4:35 SKILL_HOT_5:36 CARRY_PREV:38 CARRY_NEXT:39 ROTATE:40 RESTOCK_PREV:41 RESTOCK_NEXT:42 RESTOCK_SLOT_1:43 RESTOCK_SLOT_2:44 RESTOCK_SLOT_3:45 BAG_SLOT_UP:47 BAG_SLOT_RIGHT:48 BAG_SLOT_DOWN:49 BAG_SLOT_LEFT:50 CAMERA_VIEW:52 BAG_SLOT_ACTIONS:54 TRIGGER_PRESS:59 TRIGGER_RELEASE:61 TRIGGER_RELEASE_CONFIRM_SEC:63 TRIGGER_DEADZONE:65 TRIGGER_SKILL_GRACE:67 WEB_BTN_LT:69 WEB_BTN_RT:70 TRIGGER_ALIAS_EPS:72 TRIGGER_ALIAS_STICK_MIN:73 WEB_STICK_SUPPRESS_AXIS_TRIGGERS:75 HOLD_ACTIONS:80 MOVE_ACTIONS:81 SKILL_SLOT_ACTIONS:82 SKILL_HOT_ACTIONS:83
fn: _enter_tree:88 ensure_actions:92 move_vector:150 move_vector_for:155 stick_vector:176 stick_vector_for:180 trigger_values_for:194 trigger_latched:204 event_for_seat:211 dir_just_pressed_for:224 _coop:230 _keyboard_move_vector:235 _stick_on_device:249 _dpad_on_device:256 _trigger_values_on_device:271 right_stick_vector:297 menu_stick_vector:302 _best_stick_vector:308 dir_just_pressed:325 dir_from_event:346 bag_slot_from_event:360 dir_from_bag_slot:373 _ensure_action:387 _migrate_ambient_peek_v1:406 _migrate_ops_remap_v2:459 _strip_all_dpad_binds:505 _clear_action_events:524 _erase_joy_btn:531 _erase_key:542 _ensure_key:553 _ensure_joy_btn:562 trigger_values:577 _normalize_trigger_axis:610 _triggers_alias_left_stick:617 _web_trigger_button:634 _key:641 _joy_btn:647 _joy_axis:654

## godot/game/scripts/cooked_stall.gd (698)
const: Tuning:4 UiFont:5 SkuIcons:6
cls: ListOverlay:37
fn: setup_overlay:59 set_facing:70 stand_position:75 front_customer:80 enqueue:86 dequeue:92 queue_index_of:97 slot_position:101 _compact_queue_stands:105 face_total:120 can_accept_face:128 add_face:134 take_face:149 face_count_of:168 pantry_total:175 ingredient_count:182 can_accept_ingredient:186 add_ingredient:192 take_ingredient:206 take_all_pantry:222 take_all_face:229 can_afford_from_pantry:244 consume_from_pantry:266 refund_to_pantry:285 _first_pantry_fish:297 _game_state:304 craftable_skus:312 has_craftable:323 selected_sku:327 available_fish:335 selected_fish:343 _craft_player:350 begin_pick:361 _waiting_order_sku:384 move_pick:398 move_fish:408 _sync_fish_cursor:419 abort_pick:427 commit_craft:438 try_begin_craft:454 tick_craft:475 craft_progress:487 cancel_craft:493 _finish_craft:509 _list_anchor:531 _ingredient_line:548 _draw_craft_list:566 _draw_craft_progress:650 _refresh_label:676

## godot/game/scripts/customer/customer_mood_badge.gd (219)
const: UiFont:6 HudChromeArt:7 Y_WITH_ICONS:15 Y_COMPACT:16 MAX_TEXT_W:17
fn: _ready:31 sync:37 _draw:85 _ensure_locale_sets:130 _add_pattern:193 _matches_patterns:200 _is_routine:210 _is_alert:214 _is_positive:218

## godot/game/scripts/customer.gd (2708)
const: Tuning:5 UiFont:6 Vox:7 BoxFaceplate:8 SkuIcons:9 SkuPopup:10 PlaceShell:11 CustomerMoodBadge:12 Season:69 TEMP_CLERK_SEC:72 REQUEST_BUBBLE_TEX:101 LEAVE_TIMEOUT_SEC:110
fn: is_net_puppet:137 apply_net_pose:141 apply_net_fight_clear:150 apply_net_shopping:164 apply_net_self_service_resume:184 apply_net_checkout_seq:209 broadcast_checkout_seq_state:229 _sync_puppet_visual:246 setup:265 become_elite:291 become_boss:316 _swap_body_model:344 boss_start_list_stage:366 blocks_auto_checkout:381 has_elite_affix:385 elite_effect_lv:389 payout_total:398 apply_combo_bonus:407 _roll_pace:413 _guest_state:427 _roll_guest_appearance:433 _resolve_thief_model:444 add_dirt:450 exit_dirt:454 enter_dirt:460 on_dirt:467 gain_dissat:474 _dirt_dissat_rate:482 _dirt_mood:490 cart_total:503 begin_paying:510 cancel_pay:516 finish_paid:522 apply_close_gate:544 unsold_checkout_cart:571 clear_unsold_checkout_cart:584 occupies_store:591 can_receive_delivery:596 is_active_thief:611 apply_kind_cannon_conversion:617 resume_unpaid_leave_for_self_service:664 _broadcast_self_service_resume:692 in_fight:707 _reg:711 is_at_register:717 _physics_process:734 _tick_seek:826 _tick_seek_cooked:859 _skip_cooked_want_as_thief:897 _join_stall:910 _leave_stall_queue:924 snap_to_stall_slot:931 _tick_queue_stall:936 _stall_face_has:970 _tick_waiting_craft:978 _resolve_stall_queue_idx:1002 receive_stall_craft:1016 _take_current:1040 _take_current_cooked:1069 _after_think:1111 _try_finish_shopping:1136 _begin_checkout:1150 _lord_pull:1178 grab_items:1186 _tick_raid:1194 _end_raid:1208 _join_register:1212 _tick_queue:1223 _resolve_queue_idx:1245 _queue_index_guess:1260 _follow_queue_slot:1268 _follow_checkout_slot:1292 _follow_to:1300 _clear_route:1348 _leave:1355 _tick_leave:1390 _leave_near_exit:1399 begin_fight:1408 take_hit:1426 drop_loot_and_leave:1432 escape_with_loot:1439 _finish_thief_exit:1448 ko_scatter_and_flee:1460 ko_box_hit_and_flee:1470 dash_knock_away:1479 dash_knock_guest:1492 _play_dash_ko_hop:1558 accept_must_deliver:1569 accept_force_sell:1596 accept_toss_box:1621 _after_delivery_resume:1655 _resume_seek_after_delivery:1663 apply_toss_reject:1671 _scatter_cart:1688 _drop_cart_inplace:1704 begin_temp_clerk:1720 end_temp_clerk:1755 apply_net_temp_state:1780 _broadcast_temp_state:1798 apply_soothe:1810 apply_calm_zone:1816 _tick_temp:1822 _tick_temp_cashier:1848 _tick_temp_restock:1882 _temp_find_job:1951 _temp_missing_sku:2005 _temp_clear_plan:2023 _refresh_temp_held_carton:2028 _drop_temp_box:2032 _begin_flee:2048 _broadcast_fight_clear:2064 _tick_flee:2077 _tick_elite_affixes:2086 _elite_try_cd_affix:2097 _elite_incite:2109 _elite_contact_shelf:2134 _elite_try_smash_shelf:2151 _elite_nearby_normal_guest:2167 _elite_try_ruck_cart:2192 _elite_try_drive_off:2203 _elite_try_litter:2213 _tick_elite_passive_wander:2228 _pick_elite_wander_point:2240 _pick_boss_wander_point:2250 elite_ruck_cart:2310 elite_drive_off:2346 _roll_list:2358 _roll_list_n:2380 _sellable_pool_for_roll:2388 _fill_list_from_pool:2401 _build_visual:2411 _visual_anim:2491 _refresh_labels:2506 _bump_list:2510 _broadcast_shopping_state:2515 _list_label_text:2527 _notify_unoccupy:2550 _sku_popup:2560 _sync_list_icons:2569 _sync_request_bubble:2617 _sync_labels:2633

## godot/game/scripts/dark_side.gd (103)
const: Tuning:5 Customer:6 DURATION:8
fn: draft_count:11 roll_cashier:15 eligible:22 open_registers:41 player_blocks:61 plan:69 _assign:80

## godot/game/scripts/demo.gd (3668)
const: Tuning:5 Skills:6 StateScript:7 XpRules:8 PlayerScript:9 RestockScript:10 ShelfScript:11 Fundraise:12 DarkSide:13 ShadowCloneCast:14 ShadowCloneScript:15 DirtScript:16 OpsItemPickupScript:17 OpsItems:18 DroppedBoxScript:19 DropFlightScript:20 CashierScript:21 CustomerScript:22 ClerkScript:23 PathfinderScript:24 PrepScene:25 PauseScene:26 UiFont:27 Vox:28 RatingRules:29 FloorTilesScript:30 ProductVersion:31 DaySettle:32 BranchSettle:33 WorldBuildScript:34 OverviewCamera:35 BgmBusScript:36 NetWorldScript:37 NetDayChromeScript:38 SkillDeployScript:39 SkillCastScript:40 ClerkCastScript:41 OpsWorldScript:42 WorldSpawnScript:43 TossWorldScript:44 CookedWorldScript:45 BossWorldScript:46 DayBeginScript:47 EarlyCloseScript:48 PrepWorldScript:49 TitleScreenScript:50 LoadingScreenScript:51 NetPresentationScript:52 TaskCatalog:53 TaskTrackerScript:54 StoryState:55 StoryRules:56 ThreeVolleyVisualScript:57 TutorialDirectorScript:58 CLOSEOUT_HOLD_MSEC:79 COOP_SOFT_RADIUS:132 COOP_SOFT_PUSH:133 COOP_SOFT_MIN_PEN:135 DIRT_CELL:196
fn: _ready:216 tutorial:267 tutorial_freezes_play:272 is_interactive_prep:276 prep_freezes_player:280 enter_interactive_prep:284 open_legacy_prep_from_pause:289 show_title_screen:294 on_title_continue:304 run_with_loading:308 on_title_new_game:316 _on_show_dev_hud_changed:323 refresh_world_dev_labels:328 _begin_day:362 _clear_world:366 _build_furniture:418 _spawn_clerks:421 _on_tutorial_progress:424 note_clean:428 _seat_level:449 _xp_float:458 _seat_bump:463 kind_cannon_closeout_text:469 combo_note_qualify:477 combo_note_perfect:487 combo_break_personal:491 combo_personal:500 combo_team:506 yes_my_lord_on:512 release_player_checkout:523 seat_locks_register:544 nearest_stocked_shelf:558 cast_fundraise:573 cast_harvest_chives:576 play_skill_banner:579 cast_summon_guest:582 cast_guest_dusk:585 clear_guest_dusk:588 cast_close_gate:591 cast_three_volley:594 _track_three_volley_visual:597 _on_three_volley_visual_exiting:600 _clear_three_volley:603 _tick_three_volley:606 _resolve_three_volley_wave:609 sellable:612 customer_list_bounds:616 set_play_difficulty:622 active_difficulty:635 play_is_easy:646 dissat_gain_mult:650 dirt_spawn_interval:654 thief_appear_rate:658 _seat_thief_rate:664 _play_easy:689 queue_dissat_blocked:693 soothe_all:706 cast_dark_side:716 cast_shadow_clone:719 dismiss_shadow_clones:722 dismiss_elite_guest_specialists:725 shadow_clones:728 _clone_spawn_people:731 _clone_spawn_people_for:734 restock_holds:737 _note_restock_hold:740 _hired_cashier_registers:743 _temp_cashier_registers:746 _dark_side_player_pos:749 _caster_pos:752 _player_lock_register:755 _checkout_locked_guest:758 all_registers:761 pick_register:772 customers_near:802 customers_in_radius:826 nearest_shelf:841 random_shelf_stand:854 spawn_dirt_at:863 restock_for:867 sync_stock:874 _collect_unsold_pieces:891 _add_pieces:894 _collect_shelf_floor_pieces:897 _collect_player_carry_pieces:900 _collect_clerk_held_pieces:903 _collect_unpaid_checkout_pieces:906 _return_unsold_to_warehouse:909 _clear_credited_unsold:912 _unhandled_input:914 _closeout_input_ready:935 _return_to_prep:939 _reload_local_save_for_prep:974 configure_elite_test:1005 clear_elite_test:1012 boss_skip_cashier_clerks:1018 boss_on_list_cleared:1022 boss_checkout_wave_count:1026 boss_on_checkout_wave_done:1030 boss_on_paid:1034 boss_on_angry_leave:1039 boss_hand_deliver:1044 boss_on_wrong_toss:1050 spawn_loot_even_ring:1054 _boss_run_reject_flow:1059 _boss_run_restock_intro:1064 _boss_run_enter_cutscene:1069 _boss_run_list_cutscene:1073 _boss_run_pay_wave_cutscene:1077 _boss_run_win_flow:1081 _boss_run_fail_flow:1085 elite_test_label:1089 asking_early_close:1097 can_open_pause:1101 request_pause:1109 _on_room_paused_changed:1121 _on_session_peer_left:1134 _on_session_seats_changed:1138 _on_session_disconnect:1143 _dissolve_room_to_prep:1155 _prune_frozen_players:1186 _on_settle_payload:1201 on_pause_opened:1239 on_pause_closed:1243 shop_camera_center:1247 coop_camera_midpoint:1251 is_local_coop:1276 overview_camera_zoom:1280 apply_camera_view:1291 _on_camera_view_changed:1302 _poll_camera_view_hotkey:1306 _maintain_overview_camera:1316 _maintain_coop_camera:1331 _soft_push_players:1351 _on_show_vj_changed:1378 _clear_virtual_holds:1386 _on_pause_end_day:1398 _consider_early_close:1402 _show_early_dialog:1406 _early_input:1410 _confirm_early_close:1414 _decline_early_close:1418 _hide_early_dialog:1422 cutscene_freezes_actors:1427 world_delta:1431 customer_move_mult:1449 _process:1463 _net_tick_intents_and_sync:1535 _net_tick_once:1555 _net_client_send_intents:1565 _net_client_ingest_poses:1623 _net_apply_presentation:1650 _net_host_apply_intents:1690 _net_host_broadcast_players:1741 _alloc_agent_id:1759 _register_net_agent:1762 _on_net_agent_tree_exiting:1765 _collect_agent_transforms:1768 _apply_agent_transforms:1771 _on_agent_spawn_received:1774 _flush_pending_agent_spawns:1777 _apply_agent_spawn_payload:1780 _on_agent_state_received:1783 _flush_pending_agent_states:1786 _apply_agent_state_payload:1789 _obj_truthy:1791 _resolve_net_fight_clear:1799 _on_flight_received:1822 _flush_pending_flights:1825 _play_net_flight:1828 _on_agent_despawn_received:1831 _spawn_customer_puppet:1833 _spawn_clerk_puppet:1874 _spawn_dirt_puppet:1888 _spawn_ops_item_puppet:1907 _spawn_drop_puppet:1927 _spawn_shadow_clone_puppet:1946 _spawn_elite_guest_specialist_puppet:1960 _spawn_cannon_puppet:1976 _spawn_shelf_cannon_puppet:1995 _spawn_kind_cannon_puppet:2014 _spawn_elite_guest_cannon_puppet:2030 _spawn_calm_zone_puppet:2043 _spawn_three_volley_puppet:2055 find_shelf:2069 shelf_has:2086 take_from_shelf:2094 can_cast_self_service_operation:2121 cast_self_service_operation:2130 can_cast_light_shelves:2149 cast_light_shelves:2167 _light_shelf_fill_plan:2206 _light_shelf_candidates:2244 self_service_operation_active:2258 _tick_self_service_operation:2262 _clear_self_service_operation:2271 _index_shelf_sku:2279 _unindex_shelf_sku:2282 _on_shelf_stock_sku_changed:2285 _index_empty_shelf:2292 _unindex_empty_shelf:2295 _register_shelf:2298 _hook_warehouse_changed:2301 _on_shelf_stock_changed:2304 _on_warehouse_changed:2307 _broadcast_shelf_stock:2310 _broadcast_warehouse_stock:2313 _dump_all_stock:2316 _on_stock_state_received:2319 _flush_pending_stock_states:2322 _apply_stock_state_payload:2325 shelf_stand:2327 find_cooked_stall:2333 find_path:2336 exit_pos:2346 door_pos:2352 inside_pos:2356 guest_count:2360 thief_count:2364 thieves:2368 dirts:2380 register_customer:2392 note_customer_occupy_changed:2406 note_thief_active_changed:2417 _on_customer_exiting:2421 _count_live_elites:2437 _refresh_elite_bgm:2449 _recount_active_thieves:2456 record_stolen:2466 record_caught:2490 apply_ops_rating:2519 note_angry_leave:2536 note_wrong_deliver:2546 note_dash_guest:2556 note_fight_fail:2566 _on_paid:2570 _source_waste_after_checkout:2647 _seat_actor:2677 _actor_seat:2690 _is_player_seat:2696 _is_player_actor:2701 note_shelve:2710 note_deliver:2722 note_skill_cast:2746 task_hud_lines:2762 _setup_day_tasks:2773 _on_tasks_changed:2812 _bind_player_task_signals:2816 _skill_id_from_cast_name:2827 skip_operate:2843 tutorial_blocks_settle:2859 _finish_day:2863 _tick_guest_dusk:3016 _spawn_customer:3019 attach_tutorial_practice_pack:3022 announce_elite_customer:3038 queue_elite_zoom:3054 notify_camera_priority_idle:3061 _try_play_elite_zoom:3065 _play_elite_zoom:3077 _tutorial_blocks_thief_spawn:3088 seed_thief_for_tutorial:3091 _spawn_thief:3094 _floor:3097 _walls_and_door:3100 _run_wall:3103 _restock:3106 _make_shelves:3108 _facing:3133 _make_shelf:3136 _make_cashier:3139 _dirt_cell_key:3141 _mark_dirt_rect_cells:3144 _rebuild_dirt_block_cells:3147 seed_dirt_if_tutorial_allows:3150 _try_spawn_dirt:3153 _on_dirt_gone:3156 _try_spawn_ops_item:3159 _spawn_ops_item:3162 _on_ops_item_gone:3165 _prune_ops_items:3168 clear_ops_items_world:3171 use_ops_item:3174 _use_comfort_bomb:3177 _use_clean_bomb:3180 _use_villain_bomb:3183 _play_ops_bomb_flash:3186 _add_interactable:3189 _remove_interactable:3192 spawn_dropped_box:3195 spawn_loot_scatter:3210 spawn_loot_inplace:3219 _spawn_box_flight:3223 _emit_net_flight:3234 _clip_player_toss_path:3238 _clip_player_toss_path_ex:3242 _resolve_toss_landing:3248 _guest_wants_sku:3264 _sniper_thief_for:3268 _resolve_sniper_thief_landing:3272 _sniper_guest_for:3283 _resolve_sniper_guest_landing:3287 _sniper_shelf_for:3293 _resolve_sniper_landing:3297 _place_dropped_box:3303 play_ko_banner:3308 show_stolen_banner:3319 _play_banner_flash:3332 _make_player:3370 _spawn_seated_player:3395 _hook_player_carry:3418 _on_player_inventory_changed:3430 _broadcast_seat_carry:3437 _dump_all_carry:3457 _broadcast_seat_prompt:3485 _dump_all_prompt:3497 _on_prompt_state_received:3510 _flush_pending_prompt_states:3519 _broadcast_day_hud_state:3529 _dump_all_skill_cds:3533 _apply_prompt_state_payload:3537 _player_for_seat:3566 _on_carry_state_received:3573 _flush_pending_carry_states:3582 _apply_carry_state_payload:3592 _solid:3620 _fit_body:3623 _caption:3626 deploy_universal_cannon:3628 deploy_shelf_cannon:3631 deploy_kind_cannon:3633 deploy_elite_guest_cannon:3635 deploy_elite_guest_specialist:3637 deliver_elite_guest_specialist_item:3639 elite_guest_cannon_reserved_count:3641 reserve_elite_guest_cannon_need:3643 release_elite_guest_cannon_need:3645 resolve_elite_guest_cannon_delivery:3647 deploy_calm_zone:3651 _remove_cannon_interactable:3653 dismiss_universal_cannons:3655 dismiss_shelf_cannons:3657 dismiss_kind_cannons:3659 dismiss_elite_guest_cannons:3661 _resolve_net_kind_conversion:3663 convert_thief_to_guest:3665 cannon_hit_thief:3667

## godot/game/scripts/dirt.gd (222)
const: Tuning:3 UiFont:4 Vox:5
cls: StickHint:207
fn: is_net_puppet:20 apply_net_pose:24 refresh_dev_labels:35 setup:42 type_name:55 diss_per_sec:59 set_cleaning:64 apply_net_clean:89 is_clean_locked_by_other:95 _clean_state_fp:99 _broadcast_clean_state:112 _dirt_model:132 _sync_clean_visual:144 _build:165 _on_enter:197 _on_exit:202

## godot/game/scripts/drop_flight.gd (129)
sig: finished:10
const: Tuning:6 Vox:7 BoxFaceplate:8 POOL_CAP:28
fn: acquire:32 setup:40 _process:83 _recycle:113

## godot/game/scripts/dropped_box.gd (98)
const: Tuning:3 UiFont:4 Vox:5 BoxFaceplate:6
fn: is_net_puppet:16 apply_net_pose:20 apply_net_count:24 setup:32 take_all:56 take_count:65 _count_label_text:80 refresh_dev_labels:88 _refresh_label:92

## godot/game/scripts/elite_guest_cannon.gd (187)
const: Tuning:4 UiFont:5 Shot:6 DURATION:7
fn: is_net_puppet:23 interval:27 _ready:37 refresh_level:53 apply_net_refresh:66 refresh_label:74 _guest_sku_if_available:81 choose_target:108 _physics_process:134 dismiss:183

## godot/game/scripts/elite_guest_cannon_shot.gd (47)
fn: _ready:10 _process:14 _resolve:22 _recycle:41

## godot/game/scripts/elite_guest_specialist.gd (207)
const: GameState:4 RANGE_CELLS:6 RANGE_PX:7 RING_COLOR:8 TARGET_SCAN_SEC:9 DURATION:10
fn: setup_specialist:21 is_shadow_clone_unit:37 dash_knock:42 apply_toss_hit:46 _sync_label:50 _create_range_ring:55 interval:69 _physics_process:79 _is_serviceable:113 _sku_if_available:117 _nearest_serviceable_guest:150 _pulse_range:171

## godot/game/scripts/fish_tank.gd (306)
const: Tuning:4 UiFont:5 SkuIcons:6
cls: ListOverlay:20
fn: setup_default_fish:39 setup_overlay:50 _pick_list:62 skus:70 selected_sku:74 cycle:81 begin_pick:95 move_pick:115 commit_pick:124 abort_pick:138 take_box:148 take_pieces:152 pull_stock:172 remaining:181 stand_position:185 _game_state:189 _list_anchor:196 _draw_fish_list:213 _refresh_label:275

## godot/game/scripts/floor_tiles.gd (43)
const: Vox:4 _FALLBACK_AX:6 _FALLBACK_AY:7
fn: setup:17 _draw:32

## godot/game/scripts/fundraise.gd (104)
const: Customer:4
fn: choose:7 choose_from_register_queue:21 _eligible:36 _queued:50 _half:55 _ahead:81 _same_rank:91 _cart_n:95 _value:99 _anger:103

## godot/game/scripts/furniture_icons.gd (163)
const: SIZE:6 ROW_W:7 ROW_H:8
fn: texture:14 row_texture:39 _sprite_path:57 _category:85 _fit_square:93 _procedural:112 _blank:146 _blank_row:156

## godot/game/scripts/fx_burst.gd (106)
const: POOL_CAP:11 FX_FALLBACKS:16
fn: spawn:21 _acquire:38 _load_frames:46 _load_frame_seq:67 _process:77 _recycle:93

## godot/game/scripts/game_state.gd (3073)
sig: warehouse_changed:119
const: Tuning:4 Skills:5 XpRules:6 OpsLoadout:7 SAVE_VERSION:20 EliteClerkCatalog:21 BranchRules:22 ThemeStoreSnapshot:23 BranchState:24 StoryState:25 Merchant:26 Cultivation:27 StoryRules:28 LIGHT_ULTIMATE:29 RatingRules:30 PROLOGUE_MONEY_GOAL_1:34 PROLOGUE_MONEY_GOAL_2:35 PROLOGUE_MONEY_GOAL_3:36 PROLOGUE_PROCURE_CAN_PIECES:37 PROLOGUE_START_MONEY_MIN:41 PROLOGUE_START_MONEY:42 PROLOGUE_BOSS_FUND_REWARD:43 SCENARIO_PROLOGUE:44 SCENARIO_HISTORIC_COOKED:46 SCENARIO_ELITE_CLERK:48 SCENARIO_BRANCH:50 SCENARIO_ART_TEST:52 CELL:54 WAGE:55 LEVEL_CAP:56 XP_CLOSE:58 XP_SERVE:59 XP_CATCH:60 XP_CLEAN:61 XP_ELITE_SERVE:62 SCALE_AREA:64 SCALE_COST:65 HIRE_CAP:66 SCALE_MAX_LV:67 SCALE_MAX:69 CULTIVATION_WAIT:70 CULTIVATION_REWARD_WEIGHTS:72 CULTIVATION_RECIPES:82 FURNITURE:92 SKILL_SET_COUNT:167 SKILL_NAME_MAX:168
fn: _init:215 apply_scenario:219 is_boss_test_scenario:306 is_prologue_story_scenario:310 uses_historic_place_scenario:315 branch_system_unlocked:323 _grant_initial_goods:327 uses_prologue_content_gates:338 _seed_content_unlocks_for_scenario:347 _seed_prologue_starter_unlocks:357 unlock_all_content:364 unlock_sku:374 unlock_furniture:383 unlock_prologue_boss:394 apply_content_rewards:402 _prologue_essentials_owned:421 sync_prologue_progress_grants:431 _migrate_unlocks_from_level:468 _scenario_new:483 _scenario_tutorial:507 _scenario_prologue:517 _ensure_test_portal_owned:528 _clear_portals_for_tutorial:537 is_intro_scenario:546 tutorial_status:555 tutorial_row:562 set_tutorial_row:569 mark_tutorial_done:575 mark_tutorial_skipped:581 list_tutorial_done_ids:593 _scenario_mid:603 _scenario_late:636 _scenario_skill:683 _scenario_elite_clerk:726 _scenario_art_test:794 _scenario_branch:863 _finalize_branch_scenario:915 _scenario_self_cashier_test:925 _scenario_historic_cooked:946 _finalize_historic_cooked_scenario:989 _finalize_elite_clerk_scenario:1017 _place:1044 is_restock_type:1054 restock_category_of_type:1058 set_restock_default_sku:1067 xp_to_next:1075 _xp_need:1079 ensure_min_level:1084 ensure_min_money:1101 ensure_min_shop_scale:1111 scale_default_side:1123 spend_point:1127 reset_stats_cost:1141 reset_stats:1146 _add_stat:1159 _stat_value:1169 _base_value:1176 sku_unlocked:1183 develop:1187 start_cultivation:1212 cultivation_remaining:1216 harvest_cultivation:1220 buy_stock:1257 consume_stock:1276 consume_box:1286 credit_unsold_pieces:1294 furniture_unlocked:1311 is_grant_only_furniture:1320 furniture_owned_cap:1324 buy_furniture:1332 grant_furniture:1351 mark_fishing_taro_played:1359 add_fish:1367 consume_fish:1375 fish_count:1385 first_fish_with_stock:1390 can_afford_cooked_recipe:1399 consume_cooked_ingredients:1423 refund_cooked_ingredients:1444 deposit_cooked_result:1459 is_portal_type:1472 alloc_portal_pair_id:1476 portal_pair_color_index:1488 orphan_portal_partner:1502 remove_portals_with_pair_id:1522 unplaced:1533 placed_count:1537 footprint:1545 door_cells:1553 can_place:1562 place_item:1584 move_item:1597 remove_at:1612 item_at:1619 area_cap:1628 set_grid:1632 expand:1645 cashier_count:1661 self_cashier_count:1665 register_kind_count:1670 open_blockers:1676 _cooked_for_sale_active:1687 shelf_capacity:1694 _furn_category:1700 _has_matching_pair:1710 hire_limit:1728 hire:1732 fire:1741 cycle_role:1747 cycle_register:1762 elite_index:1770 has_elite_clerk:1774 elite_clerk_row:1778 unlock_elite_clerk:1785 elite_upgrade_cost:1803 upgrade_elite_clerk:1810 set_elite_on_duty:1829 toggle_elite_on_duty:1840 _elite_assignment:1847 _clear_elite_from_branch_posts:1851 _clear_elite_posts_in_store:1855 assign_elite_to_branch:1860 clear_elite_branch_assignment:1864 _set_branch_post:1868 assign_clerk_to_branch:1873 set_branch_policy:1877 buy_branch_stock:1881 set_branch_for_sale:1885 toggle_elite_role:1889 cycle_elite_register:1918 elite_stats:1926 on_duty_elite_clerks:1933 _elite_index:1948 _normalize_elite_roles:1956 default_skill_set_name:1972 furniture_name:1976 skill_set_name:1982 skill_set_name_is_custom:1988 equip:1992 unlock_light_ultimate:1996 can_equip_skill:2006 equip_set:2010 unequip:2046 unequip_set:2050 select_skill_set:2069 rename_skill_set:2079 cost_sum:2102 cost_sum_of:2106 loadout:2112 skill_level_of:2125 set_skill_level:2134 _levels_of:2149 _with_chosen_level:2158 ult_skill:2169 ult_of:2174 has_flag:2186 thief_spawn_rate:2193 begin_day:2200 settle:2209 raw_xp_for_counts:2263 developed_of:2276 sellable_of:2285 is_for_sale:2293 set_for_sale:2303 _sanitize_restock_defaults:2315 guest_cap:2332 spawn_every:2336 customer_list_min:2340 customer_list_max:2344 dirt_spawn_sec:2348 thief_spawn_first:2352 thief_spawn_sec:2359 thief_cap:2365 fight_sec:2370 fight_damage_mult:2375 sellable:2379 _default_for_sale_for_developed:2392 ensure_one_for_sale:2401 _ensure_one_for_sale:2405 to_dict:2427 from_dict:2561 _install_new_game_sets:2802 _install_blank_skill_sets:2812 _default_slot_ids:2820 _blank_slot_ids:2824 _make_set:2828 _mirror_selected:2835 _after_set_edit:2847 _persist_skill_edit:2853 _cost_of_ids:2859 _is_english_letters:2870 _sanitize_ult_id:2882 _migrate_single_loadout:2891 _load_skill_sets:2899 _clear_retired_skill_ids:2925 _repair_set_names:2931 _skill_sets_for_save:2944 _levels_from_save:2967 save_to_disk:2980 load_from_disk:2985 has_save:2997 delete_save:3001 appearance_skin_id:3006 appearance_tint:3010 is_skin_unlocked:3015 unlock_skin:3022 _normalized_skin_id:3036 _normalize_skin_id:3040 _parsed_unlocked_skins:3047 _parse_unlocked_skins:3051 _string_bool_dict:3058 _string_int_dict:3067

## godot/game/scripts/host/boss_world.gd (615)
const: Tuning:4 CustomerScript:5 BOSS_ALIEN_TYCOON:7 ALIEN_LIST_SIZES:9 ALIEN_PAY_WAVES:10 BOSS_MODEL_ID:11 REWARD_XP:12 REWARD_MONEY:13 REJECT_RING_BL:15 STAGE_ALL_HAND:17 STAGE_TOSS_ONLY:18
fn: bind:37 clear:41 configure:58 is_active:67 progress_remaining:71 progress_done:77 progress_total:81 should_skip_cashier_clerks:85 should_suppress_ambient:89 should_spawn_open_dirt:93 hand_delivery_rule:98 requires_perfect_toss:108 try_hand_deliver:115 on_wrong_toss:150 _take_stage_cart_for_refund:171 _collect_hand_offer:219 _inventory_covers_shopping:244 _deliver_full_list:264 _reject_delivery:290 tick_open_spawn:339 _spawn_boss:349 on_list_cleared:382 after_list_cutscene_allow_checkout:398 checkout_wave_count:416 on_checkout_wave_done:423 after_pay_wave_cutscene:437 on_boss_paid:450 on_boss_angry_leave:457 on_day_time_up:465 _complete_stage:476 apply_win_rewards:482 line_key_for_list_stage:489 run_reject_flow:507 run_restock_intro_cutscene:521 run_enter_cutscene:538 run_list_cutscene:542 run_pay_wave_cutscene:547 run_win_flow:552 run_fail_flow:563 _freeze:573 _play_cutscene:590 _show_mission_complete:607

## godot/game/scripts/host/branch_settle.gd (346)
const: BranchRules:4 ThemeStoreSnapshot:5 RatingRules:6 EliteClerkCatalog:7 Tuning:8
fn: settle_all:15 settle_one:67 format_closeout_body:162 format_signed_money:202 closeout_panel_body:209 _auto_restock:217 _clerk_wage:275 _stock_factor:285 _post_stats:309 _stats_for_ref:323

## godot/game/scripts/host/clerk_cast.gd (234)
const: DarkSide:4 ShadowCloneCast:5 ShadowCloneScript:6
fn: bind:11 cast_dark_side:14 cast_shadow_clone:49 dismiss_shadow_clones:99 dismiss_elite_guest_specialists:104 shadow_clones:111 _clone_spawn_people:126 _clone_spawn_people_for:129 restock_holds:150 _note_restock_hold:171 _hired_cashier_registers:181 _temp_cashier_registers:195 _dark_side_player_pos:209 _caster_pos:212 _player_lock_register:217 _checkout_locked_guest:229

## godot/game/scripts/host/cooked_world.gd (39)
fn: bind:7 find_cooked_stall:12 stall_has:34

## godot/game/scripts/host/day_begin.gd (285)
const: Tuning:4 StateScript:5 PathfinderScript:6 OpsItems:7 Loadout:8 RatingRules:9 BgmBusScript:10 View3DMirror:11
fn: overtime:18 no_elite:22 no_dirt:26 seasonal_goods:30 shopping_list_bonus:37 close_hour:41 open_seconds:45 bind:49 begin_day:53 _local_touch_player:281

## godot/game/scripts/host/day_phase.gd (73)
const: Tuning:4
fn: clock_hm_ampm:7 clock_text:21 phase_text:26 advance:36

## godot/game/scripts/host/day_settle.gd (305)
const: StateScript:4 ProductVersion:7
fn: can_manually_finish_merchant:10 save_closeout:14 shared_xp_for_seats:35 _seat_get:68 persist_guest_xp:74 closeout_body:103 collect_unsold_pieces:136 collect_cooked_stall_pieces:148 add_pieces:160 collect_shelf_floor_pieces:168 collect_player_carry_pieces:201 collect_clerk_held_pieces:215 collect_unpaid_checkout_pieces:242 return_unsold_to_warehouse:259 clear_credited_unsold:270

## godot/game/scripts/host/early_close.gd (202)
const: Tuning:4 UiFont:5
fn: bind:10 consider_early_close:14 _restocks_cleared:28 _registers_idle:46 show_early_dialog:53 _early_choice:111 _paint_early_focus:122 _style_early_btn:127 early_input:138 confirm_early_close:169 decline_early_close:188 hide_early_dialog:199

## godot/game/scripts/host/game_host.gd (439)
sig: host_phase_changed:10
const: DayPhase:8
fn: bump_hud:19 is_game_host:23 guest_count:29 thief_count:33 thieves:37 dirts:41 shadow_clones:45 find_path:51 world_delta:55 customer_move_mult:59 combo_note_qualify:65 combo_break_personal:69 combo_personal:73 combo_team:77 record_caught:81 combo_note_perfect:85 note_shelve:89 note_deliver:93 note_skill_cast:97 task_hud_lines:101 record_stolen:105 note_clean:109 _on_paid:113 note_angry_leave:125 note_wrong_deliver:129 note_dash_guest:133 note_fight_fail:137 spawn_dropped_box:143 cast_fundraise:156 cast_close_gate:160 cast_three_volley:164 cast_guest_dusk:168 cast_summon_guest:172 cast_harvest_chives:176 soothe_all:180 use_ops_item:184 play_skill_banner:188 play_ko_banner:192 asking_early_close:198 is_local_coop:202 notify_camera_priority_idle:206 overview_camera_zoom:210 shop_camera_center:214 coop_camera_midpoint:218 customers_near:222 customers_in_radius:226 clock_text:230 clock_hm_ampm:234 phase_text:237 shelf_stand:243 find_shelf:247 shelf_has:251 take_from_shelf:255 can_cast_self_service_operation:259 cast_self_service_operation:263 can_cast_light_shelves:267 cast_light_shelves:271 nearest_shelf:275 nearest_stocked_shelf:279 random_shelf_stand:283 exit_pos:287 door_pos:291 inside_pos:295 restock_for:299 restock_holds:303 sync_stock:307 sellable:311 play_is_easy:317 yes_my_lord_on:321 pick_register:325 seat_locks_register:329 release_player_checkout:333 queue_dissat_blocked:337 note_customer_occupy_changed:341 note_thief_active_changed:345 customer_list_bounds:349 can_open_pause:353 request_pause:357 skip_operate:361 _broadcast_seat_prompt:365 spawn_loot_inplace:371 spawn_loot_scatter:375 spawn_dirt_at:384 show_stolen_banner:388 cast_dark_side:392 cast_shadow_clone:396 deploy_calm_zone:400 deploy_universal_cannon:404 deploy_shelf_cannon:408 deploy_elite_guest_cannon:412 deploy_elite_guest_specialist:416 deliver_elite_guest_specialist_item:420 elite_guest_cannon_reserved_count:424 reserve_elite_guest_cannon_need:428 release_elite_guest_cannon_need:432 resolve_elite_guest_cannon_delivery:436

## godot/game/scripts/host/net_day_chrome.gd (226)
fn: bind:7 connect_session:11 broadcast_day_hud_state:20 on_day_hud_state_received:35 flush_pending_day_hud_states:44 apply_day_hud_state_payload:54 day_clock_payload:80 broadcast_day_clock_state:91 maybe_broadcast_day_clock:107 on_day_clock_state_received:117 flush_pending_day_clock_states:126 apply_day_clock_state_payload:136 skill_cd_net_fingerprint:159 maybe_broadcast_skill_cds:169 dump_all_skill_cds:179 on_skill_cd_state_received:193 flush_pending_skill_cd_states:202 apply_skill_cd_state_payload:212

## godot/game/scripts/host/net_world.gd (461)
const: Tuning:5 DropFlightScript:6
fn: bind:11 connect_session:15 clear_runtime:28 alloc_agent_id:43 register_net_agent:48 on_net_agent_tree_exiting:78 collect_agent_transforms:83 apply_agent_transforms:120 on_agent_spawn_received:139 flush_pending_agent_spawns:148 apply_agent_spawn_payload:157 on_agent_state_received:193 flush_pending_agent_states:201 apply_agent_state_payload:210 on_flight_received:271 flush_pending_flights:279 play_net_flight:288 emit_net_flight:304 on_agent_despawn_received:320 hook_warehouse_changed:353 on_shelf_stock_changed:360 on_warehouse_changed:366 broadcast_shelf_stock:371 broadcast_warehouse_stock:387 dump_all_stock:396 on_stock_state_received:419 flush_pending_stock_states:427 apply_stock_state_payload:436

## godot/game/scripts/host/ops_world.gd (312)
const: Tuning:4 DirtScript:5 OpsItemPickupScript:6 OpsItems:7 CustomerScript:8
fn: bind:13 _dirt_cell_key:16 _mark_dirt_rect_cells:21 _rebuild_dirt_block_cells:39 _tutorial_blocks_dirt_spawn:51 seed_dirt_if_tutorial_allows:59 _try_spawn_dirt:65 _can_spawn_dirt:86 spawn_dirt_at:95 _blocked_rect:113 _spawn_dirt:130 _on_dirt_gone:149 _try_spawn_ops_item:155 _spawn_ops_item:173 _on_ops_item_gone:183 _prune_ops_items:187 clear_ops_items_world:194 on_ops_bag_use_requested:208 use_ops_item:217 _use_comfort_bomb:245 _use_clean_bomb:264 _use_villain_bomb:277 _play_ops_bomb_flash:299 _add_interactable:302 _remove_interactable:308

## godot/game/scripts/host/overview_camera.gd (24)
const: EDGE_MARGIN:6 RETURN_RATE:7
fn: follow:11

## godot/game/scripts/host/prep_layout_controller.gd (487)
const: StateScript:6 Tuning:7 UiFont:8 Vox:9
cls: _GridOverlayNode:398 _GhostPreviewNode:419
fn: bind:31 is_active:36 is_holding:40 toggle:44 enter_mode:51 exit_mode:62 cleanup:76 _clear_hold_vars:82 _set_other_actors_visible:91 _ensure_visuals:101 _destroy_visuals:153 show_toast:167 tick:175 target_cell:191 player_in_shop_area:216 handle_input:223 _try_pickup_at_target:272 _try_place_held:291 _store_held_item:306 _open_storage_picker:315 _try_open_restock_sku_picker:342 _try_resize:369 _refresh_hud:382 _redraw_preview:391

## godot/game/scripts/host/prep_world.gd (757)
const: StateScript:7 ProductVersion:8 StoreDoorScript:9 FloorTilesScript:10 View3DMirror:11 SouthWallFadeScript:12 PlaceShell:13 UiFont:14 Vox:15 EliteClerkCatalog:16 PlayerScript:17 OverlayShellScript:18 LayoutCtrlScript:19 LOUNGE_W:21 LOUNGE_H:22 STAFF_DOOR_W:23 INTERACT_RANGE:24
cls: _ClosedSignNode:648 _LoungePropNode:664 _PrepNpcNode:697
fn: bind:40 is_active:46 is_modal_open:50 enter:58 exit_to_ops:72 open_legacy_prep_page:87 on_legacy_prep_closed:99 rebuild_shop_area:107 set_npcs_visible:131 _ensure_overlay:137 _ensure_status_banner:146 refresh_design_hint:203 _build_prep_world:210 _build_shop_walls_and_doors:279 _build_staff_lounge:353 _spawn_prep_npcs:418 _add_prep_npc:478 tick:496 _update_nearest_interactable:511 handle_input:538 _activate_interactable:559 _route_prop_page:622 _open_start_day_confirm:626 _try_start_day:634

## godot/game/scripts/host/skill_cast.gd (232)
const: Fundraise:4 Skills:5 CustomerScript:6 ThreeVolleyVisualScript:7
fn: bind:12 cast_fundraise:15 cast_harvest_chives:34 play_skill_banner:69 cast_summon_guest:81 cast_guest_dusk:96 clear_guest_dusk:108 cast_close_gate:113 cast_three_volley:147 _track_three_volley_visual:171 _on_three_volley_visual_exiting:175 _clear_three_volley:178 _tick_three_volley:185 _resolve_three_volley_wave:209

## godot/game/scripts/host/skill_deploy.gd (352)
const: ShadowCloneCast:4
fn: bind:9 deploy_universal_cannon:12 deploy_shelf_cannon:38 deploy_kind_cannon:63 deploy_elite_guest_cannon:87 deploy_elite_guest_specialist:112 deliver_elite_guest_specialist_item:141 elite_guest_cannon_reserved_count:171 reserve_elite_guest_cannon_need:177 release_elite_guest_cannon_need:203 resolve_elite_guest_cannon_delivery:217 deploy_calm_zone:237 _remove_cannon_interactable:254 dismiss_universal_cannons:266 dismiss_shelf_cannons:273 dismiss_kind_cannons:280 dismiss_elite_guest_cannons:287 _resolve_net_kind_conversion:294 convert_thief_to_guest:314 cannon_hit_thief:341

## godot/game/scripts/host/toss_world.gd (797)
const: Tuning:4 DroppedBoxScript:5 DropFlightScript:6
fn: bind:11 spawn_dropped_box:14 spawn_loot_scatter:96 spawn_loot_even_ring:118 spawn_loot_inplace:135 _spawn_box_flight:152 _toss_actor:171 _clip_player_toss_path:178 _clip_player_toss_path_ex:184 _toss_floor_block_nodes:333 _resolve_toss_landing:344 _clone_for_toss:419 _resolve_toss_clone:435 _guest_for_toss:450 _resolve_toss_guest:484 _thief_for_toss:531 _dist_point_to_segment:547 _sniper_thief_for:557 _sniper_thief_drop_pos:572 _resolve_sniper_thief_landing:576 _sniper_guest_for:608 _guest_wants_sku:632 _sniper_guest_drop_pos:643 _resolve_sniper_guest_landing:647 _sniper_shelf_for:699 _sniper_drop_pos:722 _resolve_sniper_landing:728 _shelf_for_toss:758 _place_dropped_box:789

## godot/game/scripts/host/world_build.gd (518)
const: Tuning:5 StateScript:6 RestockScript:7 ShelfScript:8 CashierScript:9 SelfCashierScript:10 PortalScript:11 CookedStallScript:12 FishTankScript:13 ClerkScript:14 FloorTilesScript:15 PlaceShell:16 UiFont:17 Vox:18 StoreDoorScript:19 SouthWallFadeScript:20 WorldTagLabelScript:21 CASHIER_MODEL_ID:23
fn: bind:29 facing:32 caption:43 caption_tag:55 solid:61 fit_body:74 run_wall:90 build_floor:117 walls_and_door:126 restock:166 make_shelf:181 make_cashier:205 make_self_cashier:219 make_portal:233 _portal_tint:246 _link_portal_partners:258 build_furniture:279 _fit_color_body:324 make_cooked_stall:342 make_fish_tank:357 spawn_clerks:366 _spawn_elite_clerks:396 index_shelf_sku:451 unindex_shelf_sku:459 index_empty_shelf:469 unindex_empty_shelf:478 on_shelf_stock_sku_changed:491 register_shelf:500

## godot/game/scripts/host/world_spawn.gd (178)
const: Tuning:4 Skills:5 CustomerScript:6 OpsItems:7
fn: bind:12 _tick_guest_dusk:15 _spawn_customer:45 _tutorial_blocks_thief_spawn:97 seed_thief_for_tutorial:105 _spawn_thief:112 tick_ambient:145

## godot/game/scripts/hud.gd (1607)
const: Tuning:3 Skills:4 UiFont:5 SkuIcons:6 SkillHudChip:7 OpsItems:8 OpsItemIcons:9 TaskHudFormat:10 HudChromeArt:11 COL_INK:14 COL_PANEL:15 COL_PANEL_EDGE:16 COL_TEXT:17 COL_MUTED:18 COL_GOLD:19 COL_TEAL:20 COL_STAMINA:21 COL_STAMINA_LOW:22 COL_STAMINA_BG:23 PILL_FONT_SIZE:26 COL_PILL_OUTLINE:27 TASKS_HEADING_PX:30 TASKS_BODY_PX:31 COL_TASKS_INK:32
fn: setup:108 bind_cast_events:161 _setup_seat_panes:170 _collect_seat_players:191 _wire_seat_player:202 _pane_dict:210 _make_seat_title:233 _make_carry_icons:242 _build_extra_seat_pane:250 _fit_left_status_panel:286 _restyle_ops_labels:295 _style_pill_labels:305 _style_pill_label:312 _style_tasks_label:326 _style_label:337 _apply_readable_label:347 _build_tr_std:351 _paint_stamina_bar:394 _make_hud_panel:412 _make_hud_label:431 _tasks_content_pad:441 _tasks_font:460 _tasks_font_size:471 _tasks_text_width:480 _tasks_text_height:491 _apply_tasks_block:503 _dock_tasks_under_left:522 _build_bottom_left_panel:557 _build_bag_cross:593 _mark_right_dirty:645 _on_viewport_resized:649 _apply_cjk_fonts:654 _flat_panel:674 _style_closeout_label:687 _style_closeout:700 _set_closeout_visible:739 show_closeout:754 set_closeout_panels:770 _process:789 _build_skip:812 _on_show_dev_hud_changed:841 _apply_dev_hud_visibility:849 _build_pause:861 _style_right_panel:914 _on_skip_operate:926 _on_pause_pressed:932 _on_show_vj_changed_pause:937 _on_log:944 _on_skill_cast:953 _sync_left:965 _pane_player:1012 _role_status_all:1020 _sync_stamina_std:1035 _sync_carry_std:1046 _fit_tr_panel:1059 _tasks_status_text:1068 _sync_right:1078 _sync_skill_hud:1085 _sync_bag_hud:1120 _skill_hud_entries:1150 _append_skill_hud_entries:1164 _skill_hud_entry_from:1188 _skill_buff_max:1215 _refresh:1233 _refresh_pane:1238 _obj_str:1332 _obj_int:1337 _sync_carry_icons:1343 _sync_carry_icons_into:1362 _rebuild_carry_icon_row:1381 _on_carry_cell_gui:1422 setup_boss_progress:1440 show_boss_progress:1448 hide_boss_progress:1454 set_boss_progress:1459 _ensure_boss_bar:1470 show_boss_dialog:1502 show_boss_mission_complete:1542 _ensure_boss_dialog:1559

## godot/game/scripts/hud_clock_hands.gd (30)
fn: _draw:19

## godot/game/scripts/input_mode.gd (130)
sig: mode_changed:7 show_vj_changed:8 clear_virtual_holds:10
fn: _ready:16 get_mode:27 is_touch:31 is_gamepad:35 is_keyboard:39 show_vj:44 note_touch:48 note_gamepad:52 note_keyboard:56 prefer_touch_for_vj:61 _on_pref_changed:66 _set_mode:72 _recompute_show:81 _input:94 _is_gameplay_key:121

## godot/game/scripts/interact_glow.gd (47)
const: TEX_SIZE:4
fn: _texture:9 _ready:26 set_span:39 _process:45

## godot/game/scripts/inventory.gd (332)
sig: changed:5
const: Tuning:3
fn: count:18 is_empty:22 can_take_pieces:26 can_take_box:30 focused_sku:35 focused_count:41 focused_run:47 trailing_run:52 cycle_focus:56 set_focus_index:67 touch_sku:79 take_pieces:93 take_box:97 add_one:102 count_of:106 remove_sku:114 remove_focused:152 remove_trailing:173 pop_trailing:178 clear:187 apply_net_items:198 grouped:210 boxes:217 net_payload_items:230 _find_slot:234 _move_slot_to_end:241 _remove_slot_at:251 _rebuild_items:257 _slots_from_net:266 _resolve_net_focus:303 _slots_equal:319 _bump:330

## godot/game/scripts/kind_cannon.gd (228)
const: Tuning:3 UiFont:4 BoxFaceplate:5 Shot:6 RADIUS:7 CAPACITY:8 TOP_FACE_POS:9 TOP_ICON_PX:10
fn: is_net_puppet:26 apply_net_pose:30 interval:34 apply_net_ammo:44 _broadcast_ammo_state:55 capacity:67 _poly:71 _ready:79 refresh:115 _sync_top_ammo_face:121 available_for:133 load_from:137 _line_clear:150 choose_target:159 _physics_process:177 dismiss:218

## godot/game/scripts/kind_cannon_shot.gd (28)
fn: _ready:8 _process:12 _resolve:20

## godot/game/scripts/layered_restock.gd (212)
const: _ROOT:5 BOARD_COUNT:6 SLOTS_PER_BOARD:7 MAX_SLOTS:8
fn: _load_slots:27 _load_tex:41 can_render:52 display_cartons:64 max_cartons:71 _ensure_nodes:75 setup:104 update_count:146 _render_n:157

## godot/game/scripts/layered_shelf.gd (251)
const: _ROOT:7 BOARD_COUNT:8 SLOTS_PER_BOARD:9 MAX_SLOTS:10
fn: _load_slots:28 _load_tex:43 _goods_tex:55 can_render:62 _ensure_nodes:81 setup:119 update_stock:162 update_stock_list:177 _render_items:187

## godot/game/scripts/loading_circle.gd (70)
const: OVERLAY_LAYER:7 RING_SIZE:8
cls: Overlay:17
fn: _ready:47 _draw_ring:60

## godot/game/scripts/loc.gd (155)
sig: locale_changed:13
const: TABLE_PATHS:7 DEFAULT_LOCALE:11
fn: _ready:21 reload:31 _load_table:39 set_locale:80 get_locale:88 locales:92 has_key:96 t:105 _lookup:112 _parse_csv_line:124

## godot/game/scripts/ops_item_icons.gd (79)
const: OpsItems:4 SIZE:6
fn: texture:12 glow_texture:30 _blank:47 _fallback:57

## godot/game/scripts/ops_item_pickup.gd (141)
const: Tuning:4 OpsItems:5 OpsItemIcons:6 UiFont:7 NAME_REVEAL_RANGE:10
fn: is_net_puppet:25 apply_net_pose:29 setup:33 _build:43 _center_name_label:77 _process:87 _tick_name_reveal:98 _player_in_reveal_range:109 _game_host:125 take:137

## godot/game/scripts/ops_items.gd (70)
const: SLOT_COUNT:4 UNLOCKED_SLOTS:6 COMFORT_BOMB:8 CLEAN_BOMB:9 VILLAIN_BOMB:10 IDS:12 SPAWN_FIRST_SEC:15 SPAWN_EVERY_MIN:16 SPAWN_EVERY_MAX:17 SPAWN_CAP:18 PICKUP_SIZE:20
fn: is_known:23 display_name:27 blurb:33 random_id:39 empty_bag:43 unlocked_count:51 first_empty_slot:55 slot_item:65

## godot/game/scripts/pathfinder.gd (161)
const: CELL:4 PAD:5 BUDGET_PER_FRAME:7 CACHE_MAX:9
fn: setup:21 begin_frame:41 _ensure_budget:48 try_find_path:57 find_path:65 _touch_cache:81 _store_cache:88 _cache_key:100 _mark_rect:105 _world_to_cell:120 nearest_open_world:128 _open_cell:135 _is_open:155

## godot/game/scripts/pause/pause_chrome.gd (199)
const: UiFont:4 COL_COCOA:7 COL_TAUPE:8 SIZE_CAPTION:9 SIZE_BODY_SM:10 SIZE_BODY:11 SIZE_HEADING_SM:12 SPACE_12:13 SPACE_24:14 SPACE_30:15 ROW_H_MAX:17 ROW_H_MIN:18 ROW_LEFT:19 ROW_RIGHT:20 VOL_ROW_LEFT:21 VOL_ROW_RIGHT:22 ROW_GAP:23 ROWS_TOP_MAIN:24 ROWS_TOP_SETTINGS:25 TITLE_LEFT:26 TITLE_RIGHT:27 TITLE_TOP:28 TITLE_BOTTOM:29 BODY_LEFT:30 BODY_RIGHT:31 BODY_TOP:32 BODY_BOTTOM:33 VOL_MINI:34 VOL_SIDE_NEST:35 GAP_MIN:36
fn: layout_header_block:39 layout_volume_row:54 mark_mini_btn:85 is_mini_btn:91 style_btn:95 ensure_pause_btn_skin:116 ensure_mini_btn_styles:157 copy_pause_btn_styles:172

## godot/game/scripts/pause_menu.gd (1430)
sig: resume_requested:10 end_day_requested:11
const: UiFont:5 PauseChrome:6 SettingsActions:7 TaskHudFormat:8 FOCUS_RESUME:13 FOCUS_TASKS:14 FOCUS_TUTORIAL:15 FOCUS_SETTINGS:16 FOCUS_LANG:17 FOCUS_END:18 FOCUS_COUNT:19 SET_SFX:21 SET_VOL:22 SET_BGM:23 SET_BGM_VOL:24 SET_STICK:25 SET_CAMERA:26 SET_BACK:27 SET_COUNT:28 TutorialCatalog:30 STICK_UI_DEAD:38
fn: setup:90 is_open:166 can_open:170 open_menu:182 close_menu:220 apply_net_pause:240 _refresh_end_day_row:249 _process:258 _refresh_copy:286 _refresh_audio_labels:361 _on_platform_pause_requested:372 _on_platform_suspended:376 _on_platform_resumed:380 _on_locale_changed:386 _on_show_dev_hud_changed:392 _refresh_hint_visibility:396 _unhandled_input:413 _settings_input:456 _lang_pick_input:486 _stick_row_visible:505 _refresh_stick_row:511 _refresh_camera_row:527 _refresh_lang_row:535 _layout_option_rows:545 _move_focus:627 _move_settings_focus:641 _activate_focus:655 _activate_settings_focus:676 _on_resume:695 _on_sfx_toggle:700 _on_vol_nudge:706 _on_vol_preview:715 _on_bgm_toggle:721 _on_bgm_vol_nudge:727 _on_bgm_vol_preview:736 _on_stick_toggle:742 _on_camera_cycle:751 _enter_lang_pick:758 _exit_lang_pick:774 _enter_tasks_detail:787 _exit_tasks_detail:801 _enter_tut_review:814 _exit_tut_review:829 _set_main_options_visible:842 _set_settings_options_visible:861 _enter_settings:880 _raise_volume_rows:897 _exit_settings:911 _wire_settings_back:924 _on_settings_back_pressed:935 _local_task_seat:940 _build_tasks_detail:949 _clear_tasks_detail:1011 _scroll_tasks_detail:1019 _tasks_detail_input:1030 _build_lang_pick:1046 _clear_lang_pick:1100 _refresh_lang_pick_labels:1109 _lang_pick_count:1119 _move_lang_pick_focus:1124 _activate_lang_pick:1133 _on_end_day:1145 _game_state:1162 _tutorial_director:1168 _lesson_review_title:1174 _build_tut_review:1184 _clear_tut_review:1252 _tut_review_count:1262 _move_tut_review_focus:1266 _activate_tut_review:1275 _tut_review_input:1290 _flash_vol_mini:1307 _paint_focus:1323 _style_btn:1375 _is_toggle:1379 _is_confirm:1390 _is_cancel:1399 _dir_of:1409

## godot/game/scripts/platform/desktop_platform.gd (87)
const: SAVE_PATH:4 SAVE_FILE:5 GUEST_PATH:6 GUEST_FILE:7
fn: write_save:10 read_save:29 has_save:35 delete_save:39 write_guest_slots:47 read_guest_slots:55 has_guest_slots:61 delete_guest_slots:65 checkpoint:74 unlock_achievement:78 get_ui_profile:84

## godot/game/scripts/platform/steam_platform.gd (147)
const: DesktopPlatform:6 SAVE_CLOUD_NAME:7 GUEST_CLOUD_NAME:8
fn: write_save:13 read_save:21 has_save:33 delete_save:39 write_guest_slots:44 read_guest_slots:52 has_guest_slots:63 delete_guest_slots:69 checkpoint:74 unlock_achievement:83 get_ui_profile:100 _steam:104 _cloud_write:110 _cloud_read:121 _cloud_exists:136 _cloud_delete:143

## godot/game/scripts/platform_services.gd (293)
sig: suspended:33 resumed:34 pause_menu_requested:35 virtual_stick_changed:37 show_dev_hud_changed:39 camera_view_changed:41
const: DesktopPlatform:11 SteamPlatform:12 SETTINGS_PATH:14 SETTINGS_SECTION:15 SETTINGS_VIRTUAL_STICK:16 SETTINGS_SHOW_DEV_HUD:17 SETTINGS_CAMERA_VIEW:18 SETTINGS_LOCALE:19 CAMERA_VIEW_NORMAL:21 CAMERA_VIEW_FAR:22 CAMERA_VIEW_OVERVIEW:23 CAMERA_VIEW_CYCLE:24 LOCALE_FALLBACK_CYCLE:30 DEFAULT_LOCALE:31
fn: _ready:56 _pick_backend:63 write_save:74 read_save:78 has_save:82 delete_save:86 write_guest_slots:90 read_guest_slots:94 has_guest_slots:98 delete_guest_slots:102 checkpoint:107 unlock_achievement:111 get_ui_profile:117 wants_touch_pad:121 show_touch_pad:126 is_virtual_stick_enabled:133 set_virtual_stick_enabled:137 toggle_virtual_stick:146 is_show_dev_hud:151 set_show_dev_hud:155 toggle_show_dev_hud:164 get_camera_view:169 set_camera_view:173 cycle_camera_view:182 get_locale:191 set_locale:195 cycle_locale:205 wants_focus_ui:215 _normalize_camera_view:220 _locale_cycle:227 _normalize_locale:242 _apply_loc_locale:250 _load_ui_settings:258 _save_ui_settings:270 _notification:280

## godot/game/scripts/player/bag_caster.gd (139)
const: BagMenuScript:4 OpsItems:5
fn: _init:11 ensure_menu:15 on_bag_hold:25 open_bag_menu:68 close_bag_menu:90 sync_hold_aim:101 set_bag_aim:105 confirm_bag:116 tick:124 _refresh_slots:131 _stick:138

## godot/game/scripts/player/carry_caster.gd (130)
const: CarryMenuScript:4
fn: _init:10 ensure_menu:14 on_carry_hold:24 open_carry_menu:61 close_carry_menu:86 set_carry_aim:97 confirm_carry:108 tick:120 _refresh_slots:126

## godot/game/scripts/player/checkout_controller.gd (392)
const: Tuning:5 Skills:6 CustomerScript:7
fn: bind:12 tick_cashier:16 _senior_cashier_lv_now:64 ensure_seq:70 try_dir:126 try_command:241 finish_checkout:279 enter_checkout_hold_idle:334 peek_senior_dual_guest:345 try_senior_dual_checkout:361

## godot/game/scripts/player/fight_controller.gd (320)
const: Tuning:5 Skills:6
fn: bind:11 begin_fight:14 tick_fight:41 fight_tap:65 fight_win_net_pending:83 fight_win:92 apply_toss_ko:106 play_ko_sequence:139 fight_fail:177 apply_net_fight_fail:194 apply_fight_fail_player:207 end_fight:220 try_dash_hits:245

## godot/game/scripts/player/frame_ticker.gd (398)
const: CircleScript:5 PromptScript:6 MenuScript:7 BoxStackScript:8 BagCasterScript:9 CarryCasterScript:10 FloorBarsScript:11 CarryStripScript:12 BagDiamondScript:13 SkillPipsScript:14 Tuning:15
fn: bind:20 ready:24 physics_process:75 tick_buffs:219 poll_stick_cardinal:252 tick_move:276 tick_dash:307 tick_slip:322 tick_status:335 regen:351 update_target:359 tick_sweeping_monk:382 sync_crowd_say:391

## godot/game/scripts/player/input_controller.gd (336)
const: Tuning:5
fn: bind:10 set_hold:14 move_state:131 input:175 cancel_input:240 move_axis:292

## godot/game/scripts/player/interact_controller.gd (365)
const: Tuning:5 OpsItems:6
fn: bind:11 preview_target:15 release_interact:64 do_short_interact:109 give_guest:165 hand_deliver:199 interact_available:260 deposit_to_cooked_stall:299 try_pickup:332

## godot/game/scripts/player/interact_scan.gd (118)
const: Tuning:4
fn: kind_of:7 interact_dist:19 nearest_kind:52 nearest_active_thief:75 nearest_stocked_shelf:98

## godot/game/scripts/player/player_bag_diamond.gd (99)
const: OpsItems:5 OpsItemIcons:6 HudChromeArt:7 WELL:12 ARM:13 ORIGIN:15 _OFF:17
fn: setup:25 pulse_empty:32 _process:37 _bag_ids:41 _filled_count:64 _draw:72

## godot/game/scripts/player/player_carry_strip.gd (133)
const: SkuIcons:5 UiFont:6 HudChromeArt:7 ICON:14 Y:16 GAP:17
fn: setup:20 pulse:26 set_select_expand:33 _process:44 _draw:52 _draw_ghost:89 _draw_well:109

## godot/game/scripts/player/player_floor_bars.gd (93)
const: HudChromeArt:4 BAR_W:10 BAR_H:11 Y0:12
fn: setup:15 note_dash:22 _process:27 _sync_stam:34 _draw:47 _draw_bar:59

## godot/game/scripts/player/player_skill_pips.gd (116)
const: SkillIcons:4 Skills:5 HudChromeArt:6 ICON:10 GAP:11 Y:12
fn: setup:15 _process:21 _draw:25 _draw_pip:90

## godot/game/scripts/player/player_view.gd (274)
const: Tuning:5 Vox:6 SkinCatalog:7 STEP_ANIMS:14
fn: bind:19 role_status_text:23 target_detail_fp:62 hud_fingerprint:89 emit_stats_if_changed:106 visual_anim:155 update_visuals:197 _tick_steps:241 appearance_tint:266

## godot/game/scripts/player/skill_cannon_caster.gd (143)
const: Tuning:4
fn: bind:10 _cancel_range_previews:15 try_cast_slot:20

## godot/game/scripts/player/skill_caster.gd (408)
const: Tuning:4 Skills:5 SkillRangeCasterScript:7 SkillInstantCasterScript:8 SkillCannonCasterScript:9 SkillUltimateCasterScript:10 SkillCloneCasterScript:11 SkillSniperCasterScript:12
fn: _init:23 bind:32 _net_client_predicting:42 setup_must_deliver_ring:46 setup_magneto_ring:50 begin_must_deliver_aim:54 cancel_must_deliver_aim:58 rebuild_must_deliver_ring:62 finish_must_deliver_aim:66 cast_must_deliver:70 must_deliver_guests:74 must_deliver_count_map:78 must_deliver_can_complete:82 must_deliver_deduct_shopping:86 must_deliver_order_guests:90 must_deliver_match_pieces:94 play_must_deliver_vfx:98 cast_summon_guest:102 begin_magneto_aim:106 cancel_magneto_aim:110 rebuild_magneto_ring:114 finish_magneto_aim:118 cast_magneto:122 play_magneto_vfx:126 cast_self_checkout:130 cast_calm_zone:134 cast_harvest_chives:138 cast_force_sell:142 on_skill_hold:146 tick_hold_open:191 open_skill_menu:200 sync_hold_aim:222 skill_aim_slot:226 set_skill_aim:231 _queue_client_skill_intent:243 confirm_skill:248 try_skill_hotkey:260 close_skill_menu:283 on_ult_hold:295 try_ult_dir:299 cast_slot:303 _cast_slot_duration_buff:332 lord_seconds:384 cast_ultimate:388 begin_cast_pose:392 play_zoom:396

## godot/game/scripts/player/skill_clone_caster.gd (28)
fn: bind:8 buff_rule_erases_active_buff:13 play_cast_sfx:17

## godot/game/scripts/player/skill_instant_caster.gd (203)
const: Tuning:4 Skills:5
fn: bind:11 cast_self_checkout:16 cast_calm_zone:33 cast_harvest_chives:42 cast_force_sell:71 cast_summon_guest:118 _cancel_range_previews:138 _finish_instant_cast:143 try_cast_slot:154

## godot/game/scripts/player/skill_range_caster.gd (444)
const: Tuning:4 Skills:5 SkuIcons:6
fn: bind:12 setup_must_deliver_ring:17 setup_magneto_ring:27 begin_must_deliver_aim:37 cancel_must_deliver_aim:50 rebuild_must_deliver_ring:60 finish_must_deliver_aim:71 cast_must_deliver:96 must_deliver_guests:164 must_deliver_count_map:189 must_deliver_can_complete:197 must_deliver_deduct_shopping:210 must_deliver_order_guests:216 must_deliver_match_pieces:230 play_must_deliver_vfx:241 begin_magneto_aim:272 cancel_magneto_aim:290 rebuild_magneto_ring:300 finish_magneto_aim:311 cast_magneto:338 play_magneto_vfx:394 try_cast_slot:429

## godot/game/scripts/player/skill_sniper_caster.gd (35)
const: Tuning:4 Skills:5
fn: bind:11 try_cast_slot:16

## godot/game/scripts/player/skill_ultimate_caster.gd (225)
const: Tuning:4 Skills:5
fn: bind:11 lord_seconds:16 on_ult_hold:26 try_ult_dir:66 cast_ultimate:88

## godot/game/scripts/player/toss_controller.gd (350)
const: Tuning:5 Skills:6
fn: bind:13 setup_drop_aim:16 drop_toss_dist:41 begin_drop_aim:44 ensure_toss_dir:53 tick_cancel_hold:63 _tick_drop_charge:80 on_cancel_release:87 abort_cancel_hold:119 sample_cancel_drop_dir:130 toss_dir_or_facing:139 drop_aim_dest:142 update_drop_aim:151 hide_drop_aim:166 discard_charged_box:174 toss_top_piece:202 _apply_toss_move_pause:238 hoop_ace_side_nudge:252 launch_piece_toss:258 sniper_toss_log:287 on_piece_drop_landed:297 drop_dir_label:301 drop_focused_box:306 drop_top_box:335 discard_top_box:343 on_drop_flight_done:347

## godot/game/scripts/player/work_ticker.gd (346)
const: Tuning:5 Skills:6
fn: bind:11 tick_action:15 tick_restock:117 tick_clean:211 clear_dirt_in_monk_range:261 tick_triggers:299 wiggle_axis:340

## godot/game/scripts/player.gd (2918)
sig: stats_changed:34 ops_bag_changed:35 log_line:39 paid:40 skill_cast:41
const: Tuning:3 Skills:4 InventoryScript:5 CircleScript:6 BoxStackScript:7 Vox:8 PromptScript:9 MenuScript:10 UiFont:11 FxBurst:12 GlowScript:13 SkuIcons:14 InteractScan:15 TossControllerScript:16 FightControllerScript:17 SkillCasterScript:18 CheckoutControllerScript:19 FrameTickerScript:20 PlayerViewScript:21 InteractControllerScript:22 WorkTickerScript:23 InputControllerScript:24 BagCasterScript:25 CarryCasterScript:26 FloorBarsScript:27 CarryStripScript:28 BagDiamondScript:29 SkillPipsScript:30 CustomerScript:31 OpsItems:32 GLOW_SPAN_SCALE:1805
fn: controls_locally:312 is_net_puppet:316 _world_authority:321 _agent_is_net_puppet:326 _move_vector:331 _ready:338 _setup_crowd_say:343 _setup_drop_aim:357 _setup_must_deliver_ring:360 _setup_magneto_ring:363 _setup_monk_tornado:365 drop_toss_dist:390 _loadout:392 _skill_at:401 _ult_sk:408 _stat_base:414 _has_flag:432 clone_snapshot:450 _refresh_passive_checkout:474 bind_visuals:484 appearance_skin_id:493 add_dirt:502 enter_dirt:506 exit_dirt:515 on_dirt:520 _prune_dirt_inplace:525 _has_dirt_type:535 _ability_mult:549 _agi_now:553 _str_now:557 _int_now:561 stamina_max_now:565 carry_boxes:569 carry_cap:574 _cycle_carry_focus:586 _on_carry_select_hold:603 _end_carry_select:622 _tick_carry_select:629 _tick_skill_right_stick:642 move_speed_rate:665 restock_seconds_now:676 checkout_seconds_now:699 _checkout_rush_bonus_now:703 _checkout_prefill_n_equipped:712 cd_left:719 buff_left:723 skill_cd_net_row:728 apply_net_skill_cd:749 skill_cd_fp:778 sniper_shelf_active:793 sniper_guest_active:798 sniper_thief_active:803 store_status_text:807 role_status_text:822 set_hold:826 move_state:830 speed_mult:834 _crowd_near:848 _crowd_near_fallback:856 _shelving:882 _cleaning:886 _in_dir_mode:890 _cashier_has_ready:920 _input:926 _begin_drop_aim:930 _tick_cancel_hold:933 _on_cancel_release:936 _abort_cancel_drop:939 _sample_cancel_drop_dir:949 _drop_aim_dest:952 _update_drop_aim:955 _hide_drop_aim:958 _game:960 _round_active:967 _asking_early:975 _mark_hud_dirty:980 _discard_top_box:984 _toss_top_piece:987 _hoop_ace_side_nudge:990 _launch_piece_toss:993 _sniper_toss_log:1002 _on_piece_drop_landed:1005 _drop_dir_label:1008 _cancel_input:1010 _physics_process:1014 _update_target:1018 _obj_str:1022 _obj_int:1027 _obj_float:1032 _emit_stats_if_changed:1041 _enqueue_cust_speed:1045 _customer_move_kind:1051 _customer_move_mult_now:1071 _world_clock_now:1102 _cust_move_pct:1130 _move_axis:1143 _joy_stick_vector:1149 _dasher_active:1160 _dash_dir_input:1165 _try_dash:1174 _dash_segment_hits:1204 _can_slip:1215 _begin_slip:1225 _drop_top_box:1240 _on_drop_flight_done:1243 _kind_of:1249 _interact_dist:1254 _nearest_kind:1258 _nearest_active_thief:1262 _nearest_stocked_shelf:1266 _store_open:1270 _faced_guests:1275 _long_kind:1299 _shelve_sku_for:1330 _shelf_can_take_carried:1345 _preview_target:1354 _nearest_repairable_self_cashier:1358 _release_interact:1376 _do_short_interact:1380 _try_self_cashier_repair_begin:1384 _try_self_cashier_repair_hit:1403 _end_self_cashier_repair:1422 _take_shelf_piece:1431 _manual_pickup_limit:1454 _guest_wants_carried:1461 _give_guest:1470 _begin_must_deliver_aim:1474 _cancel_must_deliver_aim:1477 _rebuild_must_deliver_ring:1480 _finish_must_deliver_aim:1483 _cast_must_deliver:1486 _must_deliver_guests:1489 _must_deliver_count_map:1492 _must_deliver_can_complete:1495 _must_deliver_deduct_shopping:1498 _must_deliver_order_guests:1501 _must_deliver_match_pieces:1504 _play_must_deliver_vfx:1507 _cast_summon_guest:1510 _begin_magneto_aim:1513 _cancel_magneto_aim:1516 _rebuild_magneto_ring:1519 _finish_magneto_aim:1522 _cast_magneto:1525 _play_magneto_vfx:1528 _cast_self_checkout:1531 _cast_calm_zone:1534 _cast_harvest_chives:1537 _cast_force_sell:1540 _hand_deliver:1542 apply_boss_bump:1545 _dash_guests:1561 _dash_clone:1591 _sync_interact_glow:1614 _detach_interact_glow:1629 _glow_host_now:1639 _interact_available:1654 _portal_interactable:1658 _nearest_usable_portal:1670 _try_portal_teleport:1688 _tick_portal_beam:1718 _portal_apply_warp:1740 _portal_finish_beam:1771 _shelf_interactable:1786 _restock_interactable:1795 _glow_span:1808 _tick_action:1837 _begin_fight:1841 _tick_fight:1844 _fight_tap:1847 _fight_win_net_pending:1850 _fight_win:1853 apply_toss_ko:1856 _play_ko_sequence:1859 _fight_fail:1862 apply_net_fight_fail:1865 apply_net_checkout_prompt:1867 prompt_net_row:1900 _prompt_state_fp:1921 _request_prompt_broadcast:1938 _apply_fight_fail_player:1953 _end_fight:1956 camera_priority_busy:1958 base_camera_zoom:1966 restore_base_camera:1980 _prepare_camera_for_local_focus:2006 _focus_camera_toward:2016 play_elite_focus:2033 _shake_camera:2052 _tick_camera_shake:2059 _try_dash_thief:2071 _try_dash_hits:2075 _try_wave_dirt_vfx:2079 _tick_sku_pick:2098 _cooked_stall_interactable:2114 _cooked_stall_craftable:2126 _cooked_deposit_sku:2132 _deposit_to_cooked_stall:2147 _tick_cooked_pick:2151 _abort_cooked_pick:2170 _commit_cooked_craft:2180 _tick_cooked_craft:2200 _cancel_cooked_craft:2219 _abort_restock_pick:2232 _try_pickup:2245 _tick_restock:2249 _abort_manual_clean_for_monk:2253 _activate_sweeping_monk:2261 _sync_monk_tornado:2273 _clear_dirt_in_monk_range:2282 _tick_clean:2286 _tick_drop:2290 _tick_ops_item:2317 _notify_ops_pickup:2343 _ensure_ops_bag:2348 ops_bag_ids:2354 apply_ops_bag:2362 clear_ops_bag:2379 _bag_use_suppressed:2384 _try_use_ops_bag_slot:2423 _pulse_bag_diamond_if_empty:2444 _clear_clean_hint:2453 _tick_cashier:2465 _ensure_seq:2469 _try_dir:2473 _try_command:2477 _finish_checkout:2481 _enter_checkout_hold_idle:2485 _peek_senior_dual_guest:2489 _try_senior_dual_checkout:2493 _spawn_dollar:2497 _on_skill_hold:2511 _open_skill_menu:2514 _sync_hold_aim:2517 _skill_aim_slot:2520 _set_skill_aim:2523 _confirm_skill:2526 _try_skill_hotkey:2529 _try_skill_hotkey_ring:2533 take_pending_skill_hotkey:2549 take_pending_ult_cast:2558 take_pending_aim_confirm:2564 toss_intent_snapshot:2570 apply_toss_intent:2589 restock_intent_snapshot:2606 apply_restock_intent:2617 apply_aim_confirm_intent:2644 cast_skill_hotkey:2653 _tick_triggers:2657 _close_bag_menu:2661 _close_carry_menu:2666 _on_carry_changed_for_strip:2671 _close_skill_menu:2676 _on_ult_hold:2679 _try_ult_dir:2682 _cast_slot:2685 release_checkout:2687 _lord_seconds:2704 _cast_ultimate:2707 _begin_cast_pose:2710 _spawn_fx:2712 _shared_camera:2719 _play_zoom:2730 _reset_hold:2732 _interact_try:2758 _interact_release:2769 _interact_release_held:2777 _note_delivery_combo:2783 _handle_hotkey_actions:2809 _update_visuals:2839 _usable_cannon:2845 _usable_shelf_cannon:2860 _usable_kind_cannon:2875 _usable_turret:2890 _tick_cannon:2903

## godot/game/scripts/portal.gd (106)
const: Tuning:4
fn: set_facing:20 stand_position:25 is_paired:29 can_use:33 try_begin_use:39 end_use:48 play_entry_burst:54 play_exit_burst:60 _ready:66 _process:70 apply_pair_tint:84 _ensure_burst:89

## godot/game/scripts/prep/bun_duel.gd (200)
sig: exited:3
const: Art:5 FontStyle:6 READY_TIME:7 ROUND_TIME:8 BITES_PER_BUN:9 CPU_BITES:10 COPY:11
fn: _ready:30 _label:86 _button:96 reset_round:104 advance:114 _process:131 _buns:138 _refresh:142 _press_bite:159 _input:170 _exit:195

## godot/game/scripts/prep/bun_duel_art.gd (84)
fn: reset:7 bite:13 _process:19 _box:26 _draw:30 _fighter:59 _bun:81

## godot/game/scripts/prep/can_defense_round.gd (404)
const: MAP:3 CROSSING:4 ROUTE:5 SHELVES:9 TERMINALS:10 WAVES:12 SECOND_WAVES:20 THIRD_WAVES:30 STAGES:44 WARMUP_SPEED_MULTIPLIER:45 THIEF_SPEED_MULTIPLIER:46 ROAD_HALF:47 BASE:48 SHOT_RANGE:49 BOTTLE_RANGE:50 BOTTLE_INTERVAL:51 BOTTLE_SPEED:52 ICE_RANGE:53 ICE_INTERVAL:54 ICE_DAMAGE:55 ICE_SLOW_TIME:56 ICE_SPEED_MULTIPLIER:57 BLAST:58 FLIGHT:59 INTERVAL:60 START_CASH:61 BOUNTIES:62 COST:63 BOTTLE_COST:64 ICE_COST:65 START_LIVES:66
cls: Walker:70 Tower:91 Shot:100
fn: _init:136 next_level:142 _capture_opening:150 retry:158 start_wave:174 can_place:186 cannon_cost:200 cannon_range:204 can_buy:208 place:212 tick:227 _finish:300 _impact:306 _damage:321 _pick_bottle_target:331 _pick_target:349 _circle_crossings:395

## godot/game/scripts/prep/can_defense_trial.gd (366)
sig: exited:3
const: Round:5 UiFont:6 PREFIX:7 TOWER_COLORS:8
cls: Board:10
fn: _ready:125 _label:166 _button:175 _physics_process:198 _refresh:224 _board_input:251 _input:260 _select:305 _drop:315 _toggle_buy:322 _cancel_placement:328 _next_level:333 _begin:340 _retry_if_finished:347 _restart:352 _exit:359

## godot/game/scripts/prep/cashier_duel.gd (666)
sig: exited:3
const: UiFont:5 QUESTION_COUNT:6 QUESTION_SECONDS:7 PRIMARY_QUESTION_COUNT:8 PRIMARY_QUESTION_SECONDS:9 MIN_PRICE_TENTHS:10 MAX_PRICE_TENTHS:11 PAYMENT_STEP_TENTHS:12 MODE_STANDARD:14 MODE_YEAR_1:15 MODE_YEAR_2:16 MODE_YEAR_3:17 MODE_YEAR_4:18 MODE_ORDER:19 PRIMARY_QUESTIONS:22
fn: _ready:103 _build_ui:139 _label:275 _button:283 _is_primary_mode:293 _target_question_count:297 _mode_label:301 _select_mode:307 _cycle_mode:315 _localize:323 _process:377 _start_or_restart:387 _prepare_primary_queue:401 _randomize_question:428 _press_key:453 _update_answer_display:469 _submit_answer:480 _parse_tenths:508 _end_run:521 _set_running:533 _format_money:552 _move_pad_cursor:560 _input:567 _clear_focus:639 _focus_restart_button:648 _focus_first_key:653 _exit:659

## godot/game/scripts/prep/cashier_duel_backdrop.gd (99)
fn: _draw:4 _draw_burst:20 _draw_floor:32 _draw_player:39 _draw_master:60 _draw_abacus:90

## godot/game/scripts/prep/dasher_course.gd (398)
const: Route:3 RUN_SPEED:4 JUMP_SPEED:5 GRAVITY:6 DASH_SPEED:7 DASH_DURATION:8 DASH_LIMIT:9 LIFE_LIMIT:10 START:11
cls: Trap:13 Enemy:19
fn: _ready:55 reset:71 _build_route:93 _platform:148 _trap:153 _solid:160 _shape:168 _add_enemy:176 step:188 _tick_obstacles:230 _handle_contacts:253 _lose_life:265 _respawn:276 _draw:284 _draw_platform:358 _draw_actor:369 _draw_store:382

## godot/game/scripts/prep/dasher_route.gd (47)
fn: generate:6

## godot/game/scripts/prep/dasher_trial.gd (292)
sig: exited:3
const: Course:5 UiFont:6 MILESTONE:7
fn: _ready:31 _build_ui:61 _label:110 _button:118 _warm_panel:133 _localize:145 _reset:166 _exit:178 _physics_process:186 _save_completion:207 _update_hud:222 _input:229 _clear_input:274 _move_input:281 _jump_or_start:288

## godot/game/scripts/prep/fish_tank_gallery_art.gd (202)
const: Tuning:4 UiFont:5 W:8 H:9 MAX_PER_SPECIES:10 MAX_TOTAL:11 FISH_FILL:14 FISH_EDGE:21 STOCK_PLATE:30 STOCK_PLATE_EDGE:31 STOCK_INK:32 STOCK_MUTED:33
fn: setup_from_state:43 _process:77 _box:92 _draw:96 _draw_plant:128 _draw_fish:135 _ensure_stock_ui:152 _refresh_stock_labels:186

## godot/game/scripts/prep/fishing_taro.gd (595)
sig: exited:6
const: Art:8 Tuning:9 UiFont:10 SkuIcons:11 BgmBusScript:12 BGM_STREAM:14 MAX_CASTS:16 CAST_RANGE:17 BITE_MIN:18 BITE_MAX:19 WAIT_MIN:20 WAIT_MAX:21 CAST_FLIGHT:22 SHOW_SEC:23 SHOW_CATCH_SEC:24 CATCH_ICON_PX:25 SHADOW_SPAWN_MIN:26 SHADOW_SPAWN_MAX:27
fn: setup:67 _ready:72 _build:87 _label:196 _button:204 _panel:219 _localize:231 _show_intro:240 _begin_play:247 _enter_idle:257 _physics_process:270 _poll_controls:290 _tick_idle:306 _tick_shadow:313 _tick_casting:330 _tick_waiting:358 _tick_bite:376 _tick_show:383 _try_action:395 _start_cast:413 _succeed:438 _fail:457 _show_catch_card:472 _hide_catch_card:480 _fish_catch_texture:488 _end_session_cover:497 _refresh_hud:507 _stock_line:544 _clear_input:553 _request_exit:557 _start_minigame_bgm:572 _stop_minigame_bgm:585 _exit_tree:594

## godot/game/scripts/prep/fishing_taro_art.gd (112)
const: W:4 H:5 SHORE_Y:6
fn: reset_scene:23 _process:35 _box:44 _draw:48 _draw_player:91

## godot/game/scripts/prep/hoop_ace_board.gd (296)
sig: changed:3
const: SIZE:5 ORIGIN:6 FLOOR:7 GRAVITY:8 COLORS:9 LIMITS:10 FINAL_TOWERS:11 REINFORCED_HITS:12 PATROL_SPEED:13 PATROL_LENGTH:14 TOWER_HIT_RADIUS:15 THIEF_HIT_RADIUS:16
fn: reset_board:36 _shelf:66 _thief_start:72 _thief:76 launch:81 _spawn:94 activate_power:98 _stop_thief:123 _physics_process:130 _near:174 _tip:178 _target:182 _tip_over:186 _count_hit:196 _contact:201 _complete:223 _draw:233 _box:290

## godot/game/scripts/prep/hoop_ace_trial.gd (275)
sig: exited:3
const: Board:5 UiFont:6 COPY:7 SKUS:8
fn: _ready:28 _label:64 _button:74 _double:94 _refresh:98 _cycle:120 _cycle_second:128 _cancel:137 _retry:146 _next:152 _process:166 _shoot:179 _charge:185 _board_point:194 _drag_to:198 _input:205 _exit:271

## godot/game/scripts/prep/light_quiz_intro.gd (87)
sig: dialogue_ready:3
const: UiFont:5 SPEAKERS:6 OUTRO_SPEAKERS:7
fn: _ready:15 start:55 stop:68 set_line:74 _reveal_dialogue:84

## godot/game/scripts/prep/metal_rush_chart.gd (68)
const: AUDIO_PATH:3 BEAT:4 OFFSET:5 DURATION:6 PERFECT_WINDOW:7 GOOD_WINDOW:8
fn: _init:20 expire:29 hit:38 score:63 passed:67

## godot/game/scripts/prep/metal_rush_stage.gd (48)
const: LANE_COLORS:3 TRAVEL_TIME:4 KEY_HINTS:5
fn: _draw:11

## godot/game/scripts/prep/metal_rush_trial.gd (253)
sig: exited:3
const: Chart:5 Track:6 Stage:7 FontStyle:8 COPY:9 KEYS:10 TRIGGER_PRESS:11 TRIGGER_RELEASE:12
fn: _ready:33 _panel:67 _label:79 _button:90 restart:104 _audio_time:121 _process:125 _finish:144 _refresh:156 _input:179 _exit:233 _exit_tree:243 _set_background_suspended:247

## godot/game/scripts/prep/prep_grid_view.gd (141)
const: StateScript:4 SkuIcons:5
fn: _gui_input:10 _draw:26 _draw_facing_indicator:108

## godot/game/scripts/prep/prep_icons.gd (190)
const: SIZE:6 DISPLAY:7
fn: icon_tex:11 _draw:30 _px:121 _disk:127 _ring:137 _box:147 _body:153 _tri_roof:161 _plus:169 _hline:174 _vline:178 _star:182

## godot/game/scripts/prep/prep_merchant.gd (137)
const: Merchant:3 Tuning:4
fn: allowed:12 parent:16 fill:25 activate:89 format_result:125

## godot/game/scripts/prep/prep_ops_loadout.gd (176)
const: Loadout:3 Items:4 Icons:5 UiFont:6 Tasks:7 Story:8
fn: available:14 no_elite_available:23 style_list:38 fill:71 _item_allowed:88 _add_item:92 change:105 confirm:111 request_open:132 open_confirmed:142

## godot/game/scripts/prep/prep_overlay_shell.gd (252)
sig: closed:8
const: UiFont:5 PauseChrome:6 STICK_DEAD:18
fn: setup:30 is_open:37 close_overlay:41 open_menu:53 open_confirm:62 open_info:74 _show_panel:84 _build_ui:93 _rebuild_buttons:149 _refresh_focus:167 _activate:193 _process:213 _step_focus:224 _unhandled_input:231

## godot/game/scripts/prep/prep_pages.gd (2092)
const: Merchant:4 PrepMerchant:5 Tuning:6 Skills:7 UiFont:8 PrepWidgets:9 ProductVersion:10 SfxCatalog:11 SkillIcons:12 SkuIcons:13 FurnitureIcons:14 PrepIcons:15 BgmBusScript:16
fn: is_hub_page:19 parent_page:23 apply_panel_layout:77 _layout_lobby_panels:159 _lock_info:187 is_branch_page:201 branch_entry_blocked:206 _branch_mp_blocked:210 fill:216 fill_skill_pick:343 _scenario:398 _in_room_lobby:421 _home:429 _pending_test_pack:520 _format_task_row:537 _add_pack_task_rows:557 _tasks:591 _test_story:642 _test_tasks:665 _rating_history:691 _hub_char:733 _hub_goods:752 _hub_shop:781 _hub_sys:812 _settings:833 _locale:866 _stats:881 _add_stat_row:893 _look:903 _skills:923 _add_skill_row:937 _skill_set:945 _skill_rename:988 _ult_label:1008 _light_quiz:1015 _cultivate:1042 _cultivate_rewards:1069 _cultivate_pick:1082 _fish_tank_gallery:1108 _develop:1117 _buy:1139 _for_sale:1186 _build_qty:1201 _qty_figure:1235 _qty_button:1258 _prep_row_icon:1265 _furn:1277 _expand:1322 _layout:1337 _compact_step:1392 _add_size_row:1400 _staff_tabs:1424 _role_label:1435 _clerks:1447 _elite_clerks:1489 _elite_roles_text:1512 _elite_assignment_dict:1522 _elite_place_text:1533 _elite_clerk_detail:1546 _confirm:1615 _lobby:1671 _lan_join:1721 _steam_join:1766 _confirm_host_look_line:1821 _confirm_guest_look_line:1827 _elite_test:1836 _sfx:1845 _kind_label:1861 _branches:1873 _branch_detail:1900 _branch_buy:1926 _branch_sale:1960 _branch_posts:1989 _branch_post_pick:2014 _branch_post_of_ref:2086

## godot/game/scripts/prep/prep_widgets.gd (271)
const: UiFont:4 PrepIcons:5 PREP_TITLE:6 PREP_INFO:7 PREP_LIST:8 PREP_HINT:9 PREP_BTN:10 PREP_NUM:11 HUB_TILE_H:13 HUB_ROW_H:15 OPEN_MAIN_H:16 OPEN_ELITE_H:17 DIFF_H:18 LIST_ROW_H:20 LIST_V_SEP:21 STEP_BTN_H:22 STEP_BTN_W:23 MARGIN:26 INFO_TOP:27 INFO_H:28 INFO_W:29 CONTENT_TOP:30 CONTENT_BOTTOM:31 CONTENT_W:32 LOOK_LIST_W:34 COL_BG:35 COL_CARD:36 COL_CARD_ON:37 COL_INK:38 COL_GOLD:39 COL_GOLD_HOT:40 COL_LINE:41 COL_INK_DIM:42
fn: clear:47 paint_list:57 list_row_spacer:82 name_label:92 bare_button:104 paint_btn:114 paint_open_main:130 paint_choice:143 paint_open_elite:159 paint_open_random:174 step_button:189 hub_tile:196 hub_row:219 _apply_hub_button_font:238 paint_hub_surface:243

## godot/game/scripts/prep/story_debug.gd (42)
const: StoryState:4 StoryRules:5
fn: apply:8

## godot/game/scripts/prep/swiss_lung_trial.gd (390)
sig: exited:3
const: UiFont:5 COPY:6 SPEAKERS:7 WITNESSES:8 INTERRUPTERS:9
cls: CounterArt:13
fn: _ready:80 _style:114 _label:126 _choice:136 restart:152 _text:167 _speaker:171 _locale_changed:176 _refresh:180 _advance_intro:257 _advance_offer:265 _ask:272 _answer_pending:283 _show_cards:290 _show_ask:295 _toggle_card:300 _challenge:312 _show_price:328 _advance_price:333 _finish:341 _restore_focus:346 _focus:351 _input:358 _exit:386

## godot/game/scripts/prep/thief_sniper_aisles.gd (39)
const: COLUMNS:3 ROWS:4
fn: _init:9 waypoint:20 pick_route:24 route_to:31 _route_from:35

## godot/game/scripts/prep/thief_sniper_reticle.gd (42)
const: INK:3 EDGE:4 RED:5
fn: _draw:17

## godot/game/scripts/prep/thief_sniper_store.gd (282)
const: Vox:4 Props:5 ShopGoods:6 Walls:7 SHOPPER_LOOKS:8 PRODUCTS:9 TINTS:10 COAT:11 GOODS:12
fn: build:16 _shop_fixture:51 _build_ceiling:58 _promo_display:72 _shelf:80 _build_floor:96 _wall:122 _fit_model:130 _product:145 practice_target:154 shopper:161 animate_shopper:201 tucked_loot:217 drop_clue:221 impact:231 recover_goods:238 _solid:249 _collider:255 _shape:263 _box:272

## godot/game/scripts/prep/thief_sniper_trial.gd (686)
sig: exited:3
const: Store:5 Reticle:6 Aisles:7 UiFont:8 AMMO:9 PASS_SCORE:10 ROUND_SECONDS:11 PRACTICE_SECONDS:12 PAD_DEAD_ZONE:13 PAD_AIM_SPEED:14 PAD_ZOOM_SPEED:15 TRIGGER_THRESHOLD:16 SCOPE_DURATION:17 SCOPE_SWAY_LIMIT:18 SCOPE_SWAY_RESPONSE:19 THIEF_STARTS:20 THIEF_DURATIONS:21 HIDDEN_THIEF_SLOTS:22 FRONT_CROSSING:23 REAR_ENTRANCES:24 GUEST_STARTS:25 GUEST_SPEEDS:26 TURN_PAUSE:27 QUEUE_SPEED:28
cls: Shopper:33
fn: _ready:93 _exit_tree:100 _build_view:104 _label:170 _show_panel:181 _primary_pressed:197 _capture:205 _start_round:214 _close:236 _notification:242 _pause_trial:247 _controls_text:253 _input:257 _handle_pad_menu:286 _update_zoom:302 _advance_scope:320 _set_sway:337 _aim:345 _update_pad_aim:350 _physics_process:366 _advance_shoppers:392 _move_guest:409 _move_queue_guest:447 _move_thief:462 _animate_clues:481 _spawn_thief:494 _prepare_thief:511 _assign_hidden_thieves:528 _reveal_thief:539 _pick_covered_route:556 _spawn_guest:568 _spawn_finale_queue:586 _remove_shopper:596 _shoot:603 _shot_position:639 _show_feedback:647 _end_practice:665 _update_hud:671 _finish:679

## godot/game/scripts/prep_layout_probe.gd (185)
const: DemoScript:6 ProductVersion:7 UiFont:8 PrepPages:9 CANVAS_H:11 CANVAS_W:12 PAGES:14
fn: _ready:43 _run:47 _check:93 _content_rects:129 _look_rect:146 _dump_home_gaps:163

## godot/game/scripts/prep_menu.gd (3707)
sig: start_day:36
const: Tuning:5 Skills:6 UiFont:7 StateScript:8 PrepWidgets:9 SkillIcons:10 PrepPages:11 DasherTrial:12 CanDefenseTrial:13 CashierDuel:14 BunDuel:15 HoopAceTrial:16 SwissLungTrial:17 ThiefSniperTrial:18 FishingTaroScript:19 FishTankGalleryArt:20 MetalRushTrial:21 PrepGridView:22 ProductVersion:23 SkinCatalog:24 CharacterSheet:25 Vox:26 RatingRules:27 SettingsActions:28 StoryDebug:29 PREP_TITLE:31 PREP_INFO:32 PREP_LIST:33 PREP_HINT:34 PrepMerchant:131 LightQuizIntro:135 LIGHT_QUIZ_ANSWERS:136 _STICK_DEAD:2815 _STICK_REPEAT_FIRST:2816 _STICK_REPEAT:2817
fn: setup:178 _tutorial:215 open_from_interactive_prep:221 trigger_open_day_from_world:268 _tutorial_blocks_open:274 tutorial_prep_restricts:279 tutorial_home_hub_locked:284 tutorial_shop_hub_locked:289 tutorial_goods_hub_locked:294 tutorial_char_hub_locked:299 tutorial_furniture_caps:304 tutorial_furniture_buy_block:313 tutorial_goods_sku_restricts:321 tutorial_goods_sku_allowed:330 tutorial_goods_sku_block:337 tutorial_purchase_subsidy_active:345 tutorial_subsidize_for_cost:350 _notify_tutorial_prep:357 _on_tutorial_gate_changed:370 _refresh_for_tutorial_gate:377 _on_lobby_changed:383 _on_net_error:388 _on_steam_invite_pending:397 _on_session_start_day:410 _ensure_lan_address_edit:417 _hide_lan_address_edit:431 _ensure_steam_lobby_edit:436 _hide_steam_lobby_edit:450 _bind_nodes:455 _apply_steam_join_invite_state:558 can_access_cultivation:567 _show_page:571 _refresh_chrome_copy:647 _on_locale_changed:672 _refresh:679 _pair:708 _header:714 _home_info:725 _add:736 _add_hub:743 _rebuild_hub_tiles:754 _setup_open_bar:790 _apply_chrome_button_font:812 _layout_hub_chrome:817 _place_hub_viewport:861 _paint_hub_selection:886 _paint_open_selection:903 _on_hub_pressed:913 _on_open_main_pressed:926 _diff_on:942 _sync_diff_from_demo:946 _choose_difficulty:957 _paint_diff:976 _on_diff_easy_pressed:984 _on_diff_normal_pressed:994 _on_open_elite_pressed:1004 _on_open_random_pressed:1017 _activate_locked_row:1040 _on_stat_pressed:1057 _on_stat_reset:1067 _on_stat_back:1080 _on_qty_pressed:1086 _qty_apply:1093 _on_size_pressed:1112 _nudge_grid:1121 _select_row:1147 _on_click:1154 _on_back_button:1165 _try_back_click:1171 _on_list_gui_input:1186 _activate:1209 _enter_new_game_or_scenario:1741 _apply_scenario_choice:1749 _toggle_virtual_stick:1769 _toggle_sfx:1775 _nudge_sfx_volume:1780 _cycle_camera:1785 _toggle_dev_hud:1790 _toggle_bgm:1795 _nudge_bgm_volume:1802 _set_locale:1809 _grant_test_money:1815 _set_task_test:1824 _ensure_guest_store:1849 _auto_pick_guest_slot:1856 _configure_local_seats_for_day:1867 _resolve_local_guest_for_lan:1895 _start_lan_host:1918 _start_lan_join:1934 _lobby_err_text:1958 _start_steam_host:1967 _lobby_invite_friends:1983 _start_steam_join:1989 refresh_room_sheets_from_state:2017 _lobby_start_day:2068 _try_elite_open:2072 _locked_sku_body:2086 _popup_locked_furn:2090 _funds_line:2095 _ask_develop:2099 _ask_buy:2118 _toggle_for_sale:2138 _ask_furniture:2149 _ask_expand:2166 _elite_debug_unlock_next:2184 _branch_cycle_policy:2202 _elite_branch_place:2217 _elite_has_branch_post:2224 _elite_toggle_duty_or_confirm:2229 _elite_hq_edit_or_confirm:2247 _apply_elite_hq_edit:2261 _branch_assign_conflict_place:2275 _branch_set_post_or_confirm:2304 _branch_set_post:2331 _try_hire:2361 _run_pending:2381 _popup_info:2457 _popup_confirm:2462 maybe_offer_difficulty_prompt:2467 _diff_label:2500 _apply_difficulty_prompt:2510 _open_dialog:2530 _paint_dialog:2553 _close_dialog:2558 _on_dlg_yes:2573 _on_dlg_no:2584 _dialog_accept:2593 _dialog_move:2602 _unhandled_input:2612 _dialog_action:2673 _process:2688 _move:2820 _move_hub:2867 _move_qty:2949 _move_stats:2967 _move_layout:2980 _rotate:3014 _back:3027 _return_from_dasher:3071 _return_from_prep_minigame:3076 _restart_light_quiz:3081 _save_light_quiz_win:3087 _input:3097 _press_layout:3143 _release_layout:3184 _track_drag:3256 _cancel_drag:3266 _drag_index_still:3276 _to_local:3282 _cell_of:3286 _row_at:3291 try_place:3304 _orphan_last_portal_pair:3340 _begin_hold_from_list:3354 _pickup_at_cursor:3367 _cancel_hold:3387 _discard_hold:3416 _clear_hold:3428 _set_host_skin:3440 _cycle_look_tint:3456 _ensure_look_preview:3465 _look_preview_pane_rect:3477 _place_look_preview:3485 _reset_look_stick:3505 _tick_look_preview_stick:3511 _cycle_look_preview_facing:3535 _apply_look_preview_facing:3544 _ensure_fish_gallery:3554 _show_fish_gallery:3568 _clear_fish_gallery:3576 _clear_look_preview:3583 _refresh_look_preview_from_index:3593 _refresh_look_preview:3604 _clear_mouse_sku_arm:3633 _try_begin_restock_sku_pick:3639 _sku_pick_list:3665 _nudge_sku_pick:3672 _commit_sku_pick:3681 _cancel_sku_pick:3696 _cell_px:3705

## godot/game/scripts/preview.gd (116)
const: Vox:4
fn: _ready:13 _add_stage:58 _add_camera:83 _process:91 _place_camera:95 _unhandled_input:104

## godot/game/scripts/product_version.gd (14)
const: SEMVER:5 TAG:6 TEST_TOOLS:10
fn: test_tools_enabled:13

## godot/game/scripts/restock_point.gd (387)
const: Tuning:3 UiFont:4 Vox:5 SkuIcons:6 LayeredRestock:7
cls: ListOverlay:29
fn: setup:50 skus:63 selected_sku:73 cycle:80 set_highlight:90 apply_default_sku:101 begin_pick:113 move_pick:129 commit_pick:137 abort_pick:149 take_box:159 take_pieces:164 pull_stock:185 remaining:194 _list_anchor:198 _draw_sku_list:222 _refresh:281 _restock_model_base:329 _refresh_layered:337 _process:370

## godot/game/scripts/self_cashier.gd (314)
const: Tuning:5
fn: bind_host:28 set_facing:32 is_broken:37 queue_dissat_mult:41 front_customer:45 ready_customer:51 enqueue:60 dequeue:67 queue_index_of:75 slot_position:79 _compact_queue_stands:83 back_position:101 needs_repair:105 is_guest_using:110 can_repair:114 begin_repair:119 cancel_repair:132 try_repair_hit:144 is_repairing:165 _cursor_zone:169 _ready:186 reset_for_open:191 _physics_process:199 _tick_auto_pay:216 _fail_pay_break:254 _mark_broken:265 _clear_pay_customer:274 _refresh_label:279 _ensure_repair_draw:298 _hide_repair_draw:312

## godot/game/scripts/self_cashier_repair_bar.gd (37)
const: BAR_W:6 BAR_H:7 ZONE_COLORS:8
fn: _draw:19

## godot/game/scripts/self_checkout_ring.gd (91)
const: Tuning:3 DURATION:4 MARKER_DURATION:5 RADIUS:6
fn: spawn:13 _ready:22 _physics_process:37 _setup_marker:56

## godot/game/scripts/session/branch_rules.gd (136)
const: ORIGIN_ID:4 POLICY_HIGH_PRESSURE:6 POLICY_BALANCED:7 POLICY_CUSTOMER_FIRST:8 POLICY_IDS:9 POST_MANAGER:15 POST_CASHIER:16 POST_RESTOCK:17 POST_CLEANER:18 POST_SECURITY:19 POST_IDS:20 CLERK_BASE_STR:28 CLERK_BASE_AGI:29 CLERK_BASE_INT:30 BRANCH_BASE_REVENUE:32 MANAGER_FUND_DIV:33 K_INT_FUND:34 K_STR_FUND:35 K_MGR_OPS:36 K_AGI_OPS:37 K_STR_OPS:38 DAILY_USAGE_PIECES:39 WAGE:40 SCALE_FACTOR:42 POLICY_MULT:51
fn: is_unlocked:58 normalize_policy:64 policy_fund_mult:71 policy_rating_mult:76 scale_factor:81 empty_posts:85 normalize_posts:95 _normalize_post_ref:104 has_manager:120 store_display_key:125 policy_label_key:131 post_label_key:135

## godot/game/scripts/session/branch_state.gd (239)
const: BranchRules:4 ThemeStoreSnapshot:5 Tuning:6
fn: branch_system_unlocked:9 elite_assignment:13 clear_elite_from_branch_posts:26 clear_elite_posts_in_store:42 assign_elite_to_branch:54 clear_elite_branch_assignment:77 _elite_index_of:86 set_branch_post:99 reindex_clerk_posts:124 assign_clerk_to_branch:136 set_branch_policy:165 buy_branch_stock:179 set_branch_for_sale:208

## godot/game/scripts/session/character_sheet.gd (292)
const: Skills:5 XpRules:6 CharacterSheetScript:7 TINT_COUNT:9 TINT_COLORS:10
fn: tint_color:42 blank:47 from_game_state:76 from_dict:113 to_dict:169 loadout:199 ult_skill:214 has_flag:220 appearance_tint:231 apply_xp_gain:236 summary_line:248 appearance_skin_id:253 is_skin_unlocked:258 unlock_skin:265 _xp_need:283 _levels_of:287

## godot/game/scripts/session/combo_state.gd (43)
sig: changed:6
fn: reset:12 personal_of:20 note_qualify:26 note_break_personal:33 _ensure_seat:41

## godot/game/scripts/session/cultivation.gd (110)
const: Merchant:3 Loadout:4 Season:5 Tuning:6 CONSUMABLE_ODDS:8 REGION_REWARDS:9
fn: start:21 _inventory:54 _adjust_inputs:58 _pick_result:64 _pick_consumable:77 harvest_special:93

## godot/game/scripts/session/elite_clerk_catalog.gd (391)
const: LEVEL_MAX_DEFAULT:5 GROWTH_BALANCED:8 GROWTH_BALANCED_SHORT:20 GROWTH_STR_LEAN:30 GROWTH_AGI_LEAN:42 GROWTH_INT_LEAN:54 COSTS_STANDARD:66 COSTS_PREMIUM:67 COSTS_LIGHT:68 ENTRIES:71 NPC_SKILLS:195
fn: all_ids:207 entry:214 exists:222 display_name:226 bio:236 level_max:246 max_posts:253 allowed_roles:260 default_roles:274 skill_id:298 model_id:305 stats_at:313 upgrade_cost:331 skill_def:347 skill_name:370 skill_blurb:382

## godot/game/scripts/session/guest_slots.gd (98)
const: CharacterSheet:4 MAX_SLOTS:6 VERSION:7
fn: create:13 load_from_disk:19 save_to_disk:41 clear_all:49 is_empty:54 get_sheet:61 set_sheet:67 clone_host_into:76 create_blank_at:84 label_for:92

## godot/game/scripts/session/interact_lock.gd (114)
fn: clear:10 lock_key_of:15 try_acquire_key:45 release_key:57 try_acquire:68 release:77 release_all_for_seat:83 is_held_by_other:94 holder_of:106

## godot/game/scripts/session/merchant.gd (284)
const: Items:3 Loadout:4 Tuning:5 Elite:6 THEMES:7 STATS:8 BONUS_CHANCE:9
fn: unlocked:17 item_name:24 is_specialty:28 regular_stats:32 ensure_ids:38 trip_limit:44 away:48 trip_ready:55 worker_name:59 eligible:76 chance:95 tradable:100 roll:104 dispatch:128 claim:155 _claim_at:163 deliver:193 to_save:213 load_save:217 _valid_trip:250 material_name:254 is_specialty_batch:258 start_cultivation:263

## godot/game/scripts/session/net_presentation.gd (100)
const: NET_HZ:5 NET_DT:6 AGENT_HZ:7 AGENT_DT:8 INTERP_DELAY:10 TELEPORT_PX:12 TELEPORT_PX_SQ:13 OWNED_IGNORE_PX:15 OWNED_BLEND_PX:16 OWNED_IGNORE_PX_SQ:17 OWNED_BLEND_PX_SQ:18 INTENT_STALE_TICKS:20 OWNED_BLEND_RATE:22
fn: clear:28 push_sample:32 sample:54 reconcile_owned:85 seat_key:95 agent_key:99

## godot/game/scripts/session/net_transport.gd (373)
const: DEFAULT_PORT:5 MAX_CLIENTS:8 STEAM_TEST_APP_ID:10 STEAM_LOBBY_FRIENDS_ONLY:12 STEAM_RESULT_OK:14 STEAM_LOBBY_TIMEOUT_SEC:15
fn: lan_available:24 steam_available:29 steam_running:36 _steam_singleton:47 _scene_tree:58 _apply_steam_app_id:63 ensure_steam_init:73 create_host:116 join_host:127 create_steam_host:141 join_steam_lobby:180 leave_steam_lobby:222 bind_invite_hooks:231 _connect_invite_signals:239 _on_join_requested:254 _on_join_game_requested:258 _emit_invite_lobby:264 publish_lobby:272 clear_lobby_presence:285 invite_overlay:294 parse_lobby_id_from_connect:310 parse_connect_lobby_args:329 consume_cmdline_connect_lobby:349 close_peer:370

## godot/game/scripts/session/ops_loadout.gd (119)
const: Items:4 OVERTIME:5 NO_ELITE:6 CLEAN:7 BLACK_FRIDAY:8 Season:9 SODAS:10
fn: catalog_ids:16 known:20 read_stock:24 _positive_quantity:34 grant:42 clear:49 selected:54 can_toggle:60 toggle:67 snapshot:84 commit:88

## godot/game/scripts/session/place_shell.gd (95)
const: StateScript:5 FLOOR_DEFAULT:7 FLOOR_HISTORIC:8 WALL_DEFAULT:9 WALL_HISTORIC:10 USE_THIEF_REMAKE:13 THIEF_DEFAULT:14 THIEF_HISTORIC:15 USE_CUSTOMER_REMAKE:19 GUEST_DEFAULT:20 GUEST_HISTORIC_LIVE:21 GUEST_HISTORIC_REMAKE:26
fn: uses_historic_place_shell:33 floor_model_id:43 wall_model_id:49 thief_model_id:55 historic_guest_ids:61 roll_guest_model_id:68 modern_guest_model_id:77 resolve_model_with_fallback:89

## godot/game/scripts/session/rating_rules.gd (106)
const: OPS_START:4 HISTORY_MAX:5 P1A_PERFECT_CHECKOUT:7 P1B_CHECKOUT:8 P2_ELITE_CHECKOUT:9 P3_CATCH:10 P4_CLEAN:11 P5_COMBO:12 N1_ANGRY:13 N2_STOLEN_PIECE:14 N3_THIEF_ESCAPE:15 N4_WRONG_DELIVER:16 N5_DASH_GUEST:17 N6_FIGHT_FAIL:18 DIFF_EASY:20 DIFF_NORMAL:21 DIFF_HARD:22 DIFF_ORDER:23
fn: grade_for_ops:26 grade_label_key:42 checkout_delta:60 normalize_difficulty:66 nudge_difficulty:73 difficulty_suggestion:86 streak_key:99

## godot/game/scripts/session/season_cards.gd (47)
const: Tuning:3 SUMMER:5 WINTER:6 SPRING:7 DESSERT:8 AUTUMN:9 IDS:10 GOODS:11 WEIGHT_MULTIPLIER:18
fn: has_target:21 pick_sku:28

## godot/game/scripts/session/seat_table.gd (362)
sig: seat_count_changed:12
const: CharacterSheet:6 LOCAL_PEER:8 MAX_LOCAL_SEATS:9 ROOM_MAX_SEATS:10
fn: _ready:29 _ensure_seat:33 reset_solo:45 configure_local:56 configure_lan_host:77 add_remote_seat:82 add_remote_seats:88 remove_seat:110 local_guest_seat_id:147 _sync_guest_stats_pointer:156 sheet_of:167 set_sheet:176 freeze_seat:185 clear_all_frozen:189 clear_all_ready:193 is_frozen:198 frozen_snapshot:202 sheets_snapshot:206 apply_lobby_payload:217 seats_owned_by:253 seat_owned_locally:261 is_coop:270 set_owner_peer:274 owner_peer_of:278 set_local_index:282 local_index_of:286 set_seat_ready:290 is_seat_ready:294 all_ready:298 set_role_flags:307 role_flags_of:311 snapshot:315 joy_device_for_seat:323 keyboard_owns_seat:336 seat_ids:358

## godot/game/scripts/session/session_service.gd (1188)
sig: peer_joined:8 peer_left:9 seats_changed:10 start_day:11 disconnect_session:13 lobby_changed:14 room_paused_changed:15 settle_payload_received:16 net_error:17 agent_spawn_received:19 agent_despawn_received:20 agent_state_received:21 flight_received:22 stock_state_received:24 carry_state_received:26 ops_bag_use_requested:27 prompt_state_received:29 day_hud_state_received:31 day_clock_state_received:33 skill_cd_state_received:35 steam_invite_pending:37
const: NetTransport:5 CharacterSheet:6 ROOM_MAX_SEATS:39 LOCAL_PEER_ID:40
fn: _ready:78 _setup_steam_invite_bridge:91 _on_steam_invite_lobby:103 clear_pending_steam_lobby:113 invite_steam_friends:118 has_pending_steam_invite:125 _on_seat_count_changed:129 lan_available:134 steam_available:138 is_local_transport:142 is_lan:146 is_steam:151 is_networked:155 keeps_room_after_settle:161 is_server:165 is_client:171 create_room:176 host_lan:191 host_steam:221 join_steam_lobby:253 join_room:297 close:337 set_ready:359 all_ready:370 seats_remaining:374 start_run:378 seat_table_snapshot:401 request_pause:405 request_end_day:415 next_intent_seq:428 send_intent:433 request_ops_bag_use:444 _rpc_use_ops_bag:450 broadcast_player_transforms:458 broadcast_agent_spawn:464 broadcast_agent_despawn:470 broadcast_agent_transforms:476 broadcast_agent_state:484 broadcast_flight:491 broadcast_stock_state:498 broadcast_carry_state:507 broadcast_prompt_state:516 broadcast_day_hud_state:525 broadcast_day_clock_state:534 broadcast_skill_cd_state:543 send_settle_to_clients:552 begin_post_settle_lobby:561 return_to_lobby_after_settle:577 refresh_owned_sheets:586 stash_client_home_save:597 has_client_home_stash:604 peek_client_home_stash:608 clear_client_home_stash:612 apply_client_settle_to_save:616 _on_peer_connected:709 _on_peer_disconnected:724 _on_connected_to_server:731 _on_connection_failed:754 _on_server_disconnected:759 _rpc_claim_seats:786 _rpc_claim_rejected:822 _refuse_peer:828 _disconnect_peer_now:836 _rpc_set_ready:849 _rpc_lobby_sync:862 _rpc_start_day:869 _rpc_request_pause:884 _rpc_room_paused:891 _rpc_intent:896 _rpc_player_transforms:919 _rpc_agent_spawn:937 _rpc_agent_despawn:944 _rpc_agent_transforms:951 _rpc_agent_state:968 _rpc_flight:975 _rpc_stock_state:982 _rpc_carry_state:989 _rpc_prompt_state:996 _rpc_day_hud_state:1003 _rpc_day_clock_state:1010 _rpc_skill_cd_state:1017 _rpc_settle:1024 _rpc_refresh_sheets:1042 _apply_owned_sheet_refresh:1051 _rpc_freeze_seat:1071 take_remote_intent:1078 intent_is_stale:1093 peek_player_transforms:1097 peek_agent_transforms:1106 take_pending_day_snapshot:1114 _apply_pause:1122 _broadcast_lobby:1129 _lobby_payload:1135 _handle_peer_left:1144 _sync_local_peers:1164 _teardown_peer:1171

## godot/game/scripts/session/skin_catalog.gd (181)
const: DEFAULT_SKIN:7 Vox:10 LOCOMOTION_ANIMS:13 PLAYER_ANIMS:14 FALLBACK_OK_IDS:19 ENTRIES:21 PENDING_ENTRIES:54
fn: all_ids:59 pending_ids:66 entry:73 display_name:81 id_fallback_label:85 has_idle:103 is_selectable:108 normalize:115 is_unlocked:122 unlocked_entries:138 parse_unlocked:151 missing_player_anims:161 resolve_player_anim:170

## godot/game/scripts/session/task_catalog.gd (402)
const: Tuning:5 WIRED_METRICS:8 UNWIRED_METRICS:34
fn: is_wired:47 quest_slug:51 task:55 resolve_name_key:83 resolve_desc_key:98 _is_generated_ops:113 _metric_action:122 _generated_display_name:136 _generated_display_desc:149 display_name:165 display_desc:180 pack:190 resolve_pack_name_key:204 display_pack_name:216 pack_op_tut_001:228 pack_op_man_001:240 pack_op_man_002:247 pack_st_prologue_money:256 pack_by_id:298 list_test_pack_ids:312 _templates:317 generate_ops:340

## godot/game/scripts/session/task_hud_format.gd (76)
const: TaskTracker:4
fn: hud_task_name:7 pause_task_name:15 row_mark:22 row_progress:28 hud_status_block:37 pause_task_row:61

## godot/game/scripts/session/task_tracker.gd (417)
sig: changed:6
const: TaskCatalog:4
fn: reset_seats:16 clear_day_tasks:23 load_from_save:42 to_save:54 attach_pack:65 _bag_has_id:95 note_metric:102 set_metric_absolute:130 sync_absolute_for_all_seats:153 _filters_match:158 _eval_row:174 _mark_done:203 apply_pending_rewards:213 settle_day:238 _is_floor_op:295 _floor_met:299 _cap_ok:311 hud_lines:319 progress_text:350 status_mark:373 closeout_lines:383 active_count:412

## godot/game/scripts/session/theme_store_snapshot.gd (283)
const: Merchant:4 BranchRules:5 RatingRules:6
fn: shop_field_names:10 default_theme_store:31 pack_from_state:54 hydrate_into_state:84 normalize_theme_store:112 write_back_active:141 switch_active:152 branch_candidate_ids:172 get_store_dict:192 set_store_dict:203 _dup_dict:214 _dup_placed:218 _dup_clerks:228 _parse_placed:242 _parse_clerks:253 _string_int_dict:268 _string_bool_dict:277

## godot/game/scripts/session/xp_rules.gd (78)
const: LEVEL_CAP:5
fn: xp_need:11 xp_to_next:25 rates_for_level:32 raw_xp_for_counts:43 apply_level_ups:64

## godot/game/scripts/sfx_bus.gd (231)
const: SfxCatalog:6 POOL_SIZE:8 DEFAULT_VOL_DB:9 VOLUME_STEP:10 SETTINGS_PATH:11 SETTINGS_SECTION:12 SETTINGS_MUTED:13 SETTINGS_VOLUME:14
fn: _ready:28 _process:43 set_muted:54 is_muted:64 toggle_muted:68 get_volume:73 set_volume:78 nudge_volume:85 volume_percent:90 _apply_bus:94 _load_settings:105 _save_settings:114 play:123 play_foot:148 play_foot_step:161 play_scrub:169 play_stock_loop:177 play_overcarry:185 has_id:192 catalog:196 _preload_all:200 _load_one:205 _next_player:221

## godot/game/scripts/sfx_catalog.gd (139)
const: ENTRIES:7
fn: all_ids:106 entry:113 path_for:120 trigger_for:127 by_priority:134

## godot/game/scripts/sfx_test.gd (139)
const: SfxCatalog:6 UiFont:7
fn: _ready:16 _build:23 _fill:66 _on_activated:88 _play_at:92 _unhandled_input:101 _nudge:119 _leave:133

## godot/game/scripts/shadow_clone.gd (481)
const: Tuning:6 UiFont:7 Vox:8 ShadowCloneCast:9 FxBurst:10 BoxFaceplate:11
fn: is_net_puppet:50 apply_net_pose:54 setup:63 is_shadow_clone_unit:98 begin_job:102 _sync_label:108 enter_dirt:119 exit_dirt:125 on_dirt:136 _physics_process:140 _tick_cashier:183 _tick_restock:212 _find_job:273 _missing_sku:315 _skus_on_shelves:329 _reserved_by_others:340 _clear_plan:346 _refresh_held_carton:351 _drop_box:355 dash_knock:371 apply_toss_hit:378 vanish:383 _play_dash_ko_hop:400 _checkout_need:410 _restock_need:416 walk_speed:422 _follow:432 _sync_visual:462 _clear_path:479

## godot/game/scripts/shadow_clone_cast.gd (73)
const: StateScript:4 DURATION:6 ALPHA:7 PERSON_RADIUS:8
fn: clone_count:11 cardinal_facing:16 spawn_offsets:25 spawn_positions:32 _cell_blocked:55

## godot/game/scripts/shelf.gd (281)
sig: stock_sku_changed:14 stock_changed:16
const: Tuning:5 Vox:6 SkuIcons:7 LayeredShelf:8
fn: can_accept:34 occupied_sku:45 add_items:49 take_all:64 take_one:77 take_one_and_refill:82 take_n:99 apply_net_stock:116 smash_fraction:129 has_sku:149 _after_stock_mutate:153 _emit_sku_change:159 stand_position:166 fill_level:170 _shelf_model_base:182 _refresh:190 _process:264

## godot/game/scripts/shelf_cannon.gd (202)
const: Tuning:3 UiFont:4 Shot:5 RADIUS:6 CAPACITY:7
fn: is_net_puppet:24 apply_net_pose:28 apply_net_ammo:32 _broadcast_ammo_state:43 capacity:55 interval:59 _ready:63 refresh:87 available_for:98 load_from:102 reset_aim:116 choose_target:121 _physics_process:141 tick_fire:155 dismiss:192

## godot/game/scripts/skill_icons.gd (110)
const: SIZE:6 ROW_W:7 ROW_H:8
fn: texture:15 row_texture:33 locked_row_texture:52 _blank:76 _blank_row:86 _fallback:96

## godot/game/scripts/skill_menu.gd (230)
const: UiFont:6 SkillIcons:7 HudChromeArt:8 AIM_CANCEL:10 OUTER_R:12 SLOT_R:13 CANCEL_R:14 CD_RING_R:15 DEADZONE:17 _POS:32
fn: _ready:41 set_slots:45 loadout_index_for_aim:88 set_aim:94 aim_from_stick:104 _angle_dist:127 _process:134 _draw:140 _draw_cancel:154 _draw_skill_slot:172 _draw_title_banner:212

## godot/game/scripts/skills.gd (406)
const: Tuning:4 HOLD_MENU_SEC:6 ACTIVE_DURATION:7 ACTIVE_CD:8 ULT_DURATION:9 ULT_CD:10 RESTOCK_CIRCLE_LV1:13 RESTOCK_CIRCLE_LV2:14 DIR_UP:16 DIR_DOWN:17 DIR_LEFT:18 DIR_RIGHT:19 EQUIPPED:22 ULTIMATE:64 DIR_TO_SLOT:76 ACTIVES:127 PASSIVES:158 ULTS:182 GUEST_DUSK_DURATION:194 GUEST_DUSK_COUNT:195 GUEST_DUSK_INTERVAL:196 SWEEPING_MONK_BODY_LENGTHS:326 SWEEPING_MONK_RANGE:327 SWEEPING_MONK_RANGE_SQ:328
fn: slot:79 is_active:85 localize:90 by_id:102 catalog:115 quick_swallow_pieces:173 prep_picks_level:200 calm_zone_body_lengths:227 calm_zone_radius:237 calm_zone_dissat_per_sec:241 dasher_seconds:251 hoop_ace_seconds:261 senior_cashier_seconds:271 force_sell_count:281 summon_guest_count:291 harvest_chives_count:301 magneto_body_lengths:311 magneto_range:321 sweeping_monk_seconds:331 must_deliver_body_lengths:341 must_deliver_range:351 must_deliver_max_guests:355 senior_cashier_command_count:366 senior_cashier_dual_proc:371 checkout_rush_revenue_pct:382 checkout_speed_prefill:393 restock_circle_mult:399

## godot/game/scripts/sku_icons.gd (377)
const: Tuning:7 SIZE:9 ROW_W:11 ROW_H:12 KIND_MISS:13 KIND_OK:14 KIND_BAD:15
fn: texture:22 _fit_square:52 badge_texture:75 row_texture:98 _blank_row:117 make_tex_rect:127 make_sprite:138 _draw_sku:148 _fill_soft_bag:217 _fill_milk_carton:235 _fill_trap_cup:250 _fill_rect:262 _stroke_rect:268 _fill_circle:275 _fill_ellipse:279 _stroke_ellipse:290 _fill_triangle:302 _edge_x:316 _hline:323 _vline:328 _line:333 _draw_tick:354 _draw_cross:361 _draw_qmark:366 _put:374

## godot/game/scripts/sku_popup.gd (40)
const: SkuIcons:4 HOLD_SEC:6 RISE_PX:7
fn: play:10 _boot:21

## godot/game/scripts/south_wall_fade.gd (99)
const: Vox:8 FADE_ALPHA:10 FADE_SECS:11 ACTOR_HALF_W:13 ACTOR_HEIGHT:14 ACTOR_FOOT_PAD:15 FIXTURE_HEIGHT:17 ACTOR_FIELDS:18
fn: setup:26 segment_rect:36 actor_rect:48 fixture_rect:52 overlaps:56 _process:63 step:68 collect_occluded:78

## godot/game/scripts/store_door.gd (87)
const: Vox:6 FRAMES:8 OPEN_SECS:10 CLOSE_SECS:11 HOLD_SECS:13 ZONE_HALF_W:15 ZONE_HALF_H:16 ACTOR_FIELDS:17
fn: setup:27 _process:38 step:43 frame_index:58 in_zone:62 _anyone_near:67 _node_in_zone:84

## godot/game/scripts/story/story_rules.gd (79)
const: SLOT_PROLOGUE:4 SLOT_CHAPTER_01:5 SLOT_CHAPTER_02:6 SLOT_THEME_SELECT:7 SLOT_CHAPTER_03:8 SLOT_DAILY_LOOP:9 FLAG_PROLOGUE_BOSS_CLEARED:11 FLAG_CH01_PLACEHOLDER:12 FLAG_CH02_PLACEHOLDER:13 PACK_PROLOGUE_MONEY:15 THEME_HISTORIC:16 THEME_BREAK:17 EA_BINDABLE_THEMES:20
fn: is_story_active:23 next_slot:27 pack_id_for_slot:41 can_bind_theme:50 flag_true:56 pack_completed:62 theme_cleared:72

## godot/game/scripts/story/story_state.gd (273)
const: StoryRules:4 TaskCatalog:5 ThemeStoreSnapshot:6 BranchRules:7
fn: begin_story:10 clear_story:26 set_blocked:36 mark_flag:42 mark_placeholder_clear:50 note_completed_pack:62 sync_completed_packs_from_tasks:75 _try_note_pack:84 _bag_task_done:114 is_slot_complete:125 try_advance:151 try_advance_after_settle:174 can_bind_theme:181 bind_theme:187 _enter_slot:219 debug_force_advance:250

## godot/game/scripts/three_volley_visual.gd (79)
const: LIFETIME:9 FLASH_DURATION:10 VOLLEY_TIMES:11 MUSKET_RED:12 MUSKET_DARK:13 FLASH:14
fn: setup:17 _process:25 _draw:33 _draw_musketeer:66

## godot/game/scripts/touch_pad.gd (378)
sig: stick_changed:9 hold_changed:10 skill_hotkey:12
const: UiFont:14 SkillIcons:15 LAYOUT_INTERACT:21 LAYOUT_CLUSTER_PAD:22 LAYOUT_DASH:23 LAYOUT_CANCEL:24 LAYOUT_FAN_R:27 LAYOUT_FAN_ANG:28 LAYOUT_ULT_R:36 LAYOUT_ULT_ANG:37
fn: _ready:56 _rebuild:62 _metrics:79 _build:93 _build_right_cluster:124 _circle_panel:193 _face_btn:211 _skill_btn:233 _btn_style:255 _process:269 _emit_hold:298 _to_stick_local:302 _input:306 _apply_stick:359 _reset_stick:374

## godot/game/scripts/tuning.gd (872)
const: STR:4 AGI:5 INT:6 CAT_DRY:8 CAT_FROZEN:9 CAT_ICE:10 CAT_COOKED:12 DRY_SKUS:14 FROZEN_SKUS:15 ICE_SKUS:16 COOKED_SKUS:17 SELLABLE_SKUS:18 FISH_IDS:25 FISH_WEIGHTS:27 CRAFT_ONLY_SKUS:35 COOKED_INGREDIENT_SKUS:37 COOKED_RECIPES:39 SKU_IDS:52 SKU_COLOR:57 SKU_PRICE:78 SKU_COST:87 SKU_DEVELOP:94 SKU_UNLOCK_LV:103 BOX_SIZE:112 SHELF_CAP:113 RESTOCK_PIECES:115 RESTOCK_BOXES:116 STR_EFFECT_CAP:117 BODY_LENGTH:121 WALK_SPEED:122 PLAYER_MOVE_MULT:123 AGI_MOVE_REF:124 AGI_EFFECT_CAP:125 RUN_SPEED_MULT:126 DASH_DISTANCE:127 DASH_TIME:128 RUN_HOLD_THRESHOLD:130 DROP_HOLD_SEC:132 DROP_TOSS_BODY_LENGTHS:134 DROP_TOSS_DIST:135 DROP_DIR_DEADZONE:136 DROP_FLIGHT_SEC:138 DROP_FLIGHT_BASELINE_BODY_LENGTHS:140 DROP_FLIGHT_SPEED_FACTOR:141 DROP_TOSS_MOVE_PAUSE_SEC:143 DROP_FLIGHT_SPINS:145 DROP_FEET_OFFSET:146 HOOP_ACE_SECOND_DELAY_SEC:148 HOOP_ACE_SIDE_OFFSET:149 DROP_AIM_LINE_COLOR:152 DROP_AIM_MARK_COLOR:153 DROP_FLIGHT_TRAIL_COLOR:154 DROP_SHELF_HIT_RADIUS:156 DROP_THIEF_HIT_RADIUS:158 LOOT_INPLACE_MAX:160 STAMINA_PER_STR:161 RUN_STAMINA_PER_SEC:162 DASH_STAMINA_COST:163 STAMINA_REGEN_PER_SEC:164 STAMINA_REGEN_DELAY:165 OVERWEIGHT_AT_CAP_MULT:166 OVERWEIGHT_OVER_CAP_MULT:167 DIRT_MULT:168 DIRT_TRASH:169 DIRT_TRASH_CAN:170 DIRT_TRASH_SNACK:171 DIRT_TRASH_COFFEE:172 DIRT_TRASH_VARIANTS:173 DIRT_PUDDLE:174 DIRT_VOMIT:175 DIRT_SIZE:176 DIRT_START_COUNT:177 DIRT_CAP:178 DIRT_SPAWN_SEC:179 TRASH_STAMINA_PER_SEC:180 DISSAT_DIRT_TRASH:181 DISSAT_DIRT_PUDDLE:182 DISSAT_DIRT_VOMIT:183 SLIP_BODY_LENGTHS:184 SLIP_TIME:185 STUN_SEC:186 SICK_SEC:187 SICK_ABILITY_MULT:188 CLEAN_WIGGLE_PER_SEC:189 THIEF_CAP:190 THIEF_SPAWN_FIRST:191 THIEF_SPAWN_SEC:192 THIEF_LIST_MIN:193 THIEF_LIST_MAX:194 FIGHT_SEC:195 FIGHT_DOWN_SEC:196 FIGHT_ZOOM:198 FIGHT_KO_ZOOM:199 FIGHT_HIT_SHAKE:200 FIGHT_HIT_SHAKE_SEC:201 FIGHT_KO_SHAKE:202 FIGHT_KO_FLASH_SEC:203 LOOT_SCATTER_MELEE_MIN:205 LOOT_SCATTER_MELEE_MAX:206 LOOT_SCATTER_DASH_MIN:207 LOOT_SCATTER_DASH_MAX:208 LOOT_SCATTER_MIN_GAP:209 LOOT_SCATTER_FLIGHT_SEC:210 HIT_AT_10:211 HIT_AT_50:212 DASH_HIT_RANGE:214 DASH_HIT_RANGE_SQ:215 CROWD_RADIUS:217 CROWD_RADIUS_SQ:218 CROWD_SPEED_MULT:219 DASH_GUEST_DISSAT:221 DASH_GUEST_STUN_SEC:222 DELIVER_PIECE_DISSAT:224 TOSS_GUEST_WRONG_DISSAT:226 DROP_GUEST_HIT_RADIUS:228 STAT_RESET_FEE_PER_LEVEL:230 SPEED_MAX_MULT:231 SPEED_FLOOR:232 CAMERA_ZOOM:234 CAMERA_ZOOM_FAR:236 INTERACT_RANGE:237 INTERACT_RANGE_SQ:238 FACE_DOT:239 SEEK_SHELF_REFRESH_SEC:241 CLERK_JOB_SEARCH_SEC:243 SECURITY_DETECT_PX:245 SECURITY_CATCH_PX:246 SECURITY_CATCH_COOLDOWN_SEC:247 SECURITY_CHASE_SPEED_MULT:249 CLEANER_DETECT_PX:251 CLEANER_ARRIVE_PX:252 SKU_PICK_HOLD:253 COOKED_CRAFT_SEC:255 RESTOCK_SECONDS_AT_10:256 RESTOCK_SECONDS_AT_50:257 CLEAN_SECONDS_AT_10:258 CLEAN_SECONDS_AT_50:259 CHECKOUT_SECONDS_AT_10:260 CHECKOUT_SECONDS_AT_50:261 CD_RATE_AT_10:262 CD_RATE_AT_50:263 INT_EFFECT_CAP:264 RESTOCK_REAL_SEC:266 OPEN_REAL_SEC:267 GAME_START_HOUR:268 OPEN_HOUR:269 CLOSE_HOUR:270 CUSTOMER_AGI:272 CUSTOMER_SPAWN_MIN:273 CUSTOMER_SPAWN_MAX:274 CUSTOMER_CAP:275 LIST_MIN:276 LIST_MAX:277 LIST_HARD_MAX:278 HISTORIC_COOKED_LIST_WEIGHT:281 EASY_LIST_CAP:283 EASY_DIRT_INTERVAL_MULT:284 EASY_DIRT_START:285 EASY_THIEF_RATE_MULT:286 EASY_DISSAT_MULT:287 LINGER_SEC:288 THINK_SEC:289 DISSAT_MAX:290 DISSAT_MISS:291 DISSAT_QUEUE_PER_SEC:292 DISSAT_STALL_WAIT_PER_SEC:294 DISSAT_DIRT_PER_SEC:295 SELF_CASHIER_PAY_SEC:298 SELF_CASHIER_DURABILITY_MAX:299 SELF_CASHIER_DRAIN_PER_GUEST:301 SELF_CASHIER_DRAIN_PER_SEC:302 SELF_CASHIER_BREAK_DISSAT:303 SELF_CASHIER_REPAIR_HZ:304 CUSTOMER_ARRIVE_DIST:320 QUEUE_SLOT_ARRIVE_DIST:323 QUEUE_DIRECT_FOLLOW_DIST:326 CUSTOMER_SHELF_REACH:327 ELITE_SPAWN_CHANCE_MIN:329 ELITE_SPAWN_CHANCE_MAX:330 ELITE_TEST_SPAWN_CHANCE:332 ELITE_CONTACT_DIST:333 ELITE_INCITE_RADIUS:334 ELITE_AFFIX_CD_MIN:335 ELITE_AFFIX_CD_MAX:336 ELITE_ZOOM_SEC:337 PORTAL_BEAM_SEC:339 PORTAL_WARP_AT:340 ELITE_REVENUE_MULT:341 ELITE_LIST_MULT:342 ELITE_AFFIX_IDS:343 ELITE_MAX_UNLOCKED_LV:347 LAYER_WALLS:348 LAYER_FURNITURE:349 LAYER_CUSTOMERS:350 CHECKOUT_CMD_FLOOR:434 CHECKOUT_PERFECT_REVENUE_MULT:455 HARD_DIRT_INTERVAL_MULT:730 HARD_DIRT_START:731 HARD_THIEF_RATE_MULT:732 HARD_DISSAT_MULT:733 HARD_EXP_MULT:734 HARD_MONEY_MULT:735
fn: self_cashier_repair_heal:307 agi_mult:353 str_for_effects:357 stamina_max:361 dash_charges_from_str:365 run_seconds_from_str:369 carry_boxes_from_str:373 carry_items_from_str:378 cost_for_pieces:382 sku_piece_price_label:387 agi_for_effects:392 _agi_circle_seconds:396 restock_seconds:401 clean_seconds:405 int_for_effects:409 checkout_seconds:413 checkout_int_cmd_reduce:420 checkout_command_count:437 checkout_int_revenue_bonus:442 checkout_perfect_revenue_mult:458 checkout_revenue_amount:463 cd_rate:472 cd_seconds:477 sku_name:481 fish_name:490 is_craft_only:496 is_fish_id:500 is_cooked_ingredient:504 roll_fish_id:509 cooked_recipe:524 sku_price:529 category_of:533 skus_for:545 command_count:556 hit_damage:562 is_trash_dirt:567 roll_trash_variant:571 resolve_dirt_type:576 dirt_type_name:582 drop_offset:596 player_drop_flight_sec:604 drop_charge_per_sec:612 loot_even_ring_positions:617 loot_scatter_positions:632 loot_piles_from_cart:676 dirt_color:691 list_hi:703 list_lo:707 dirt_interval:711 dirt_start:715 thief_rate:719 dissat_gain:723 difficulty_dirt_interval:738 difficulty_dirt_start:746 difficulty_thief_rate:754 difficulty_dissat_mult:762 difficulty_exp_mult:770 difficulty_money_mult:774 dirt_dissat:778 random_dirt_type:789 elite_spawn_chance:794 elite_list_mult:798 elite_affix_count:802 elite_affix_effect_lv:807 elite_smash_pct:811 elite_ruck_pct:827 elite_incite_per_sec:831 elite_drive_dissat:835 elite_litter_pool:839 elite_roll_affixes:848 elite_roll_level:858 dir_name:862

## godot/game/scripts/tutorial/tutorial_catalog.gd (763)
fn: all_lessons:5 lesson_by_id:30 lessons_for_phase:37 _page:47 _step:55 _prep_open_shop:78 _prep_buy_stock:116 _prep_shop_layout:150 _prep_allocate_stats:188 _prep_equip_skills:224 _prep_develop_goods:259 _prep_buy_new_goods:296 _prep_buy_new_furn:333 _prep_buy_cashier:379 _prep_hire_clerk:423 _prep_layout_expand:457 _ops_shelve:493 _ops_clean:523 _ops_checkout:550 _ops_thief:579 _ops_deliver:609 _ops_finish_day:638 _ops_use_skills:669 _ops_rating:700 _ops_empty_shelf:739

## godot/game/scripts/tutorial/tutorial_director.gd (898)
sig: gate_changed:7 progress_changed:8
const: Catalog:4 ModalScene:5 PURCHASE_SUBSIDY_LESSONS:614
fn: _ready:26 setup:31 reset_runtime:37 clear_runtime_flags:56 notify_flag:61 has_forced_step:75 is_modal_open:79 close_modal_if_open:83 blocks_open_day:91 blocks_settle:95 prep_restrict:105 prep_hub_target_locked:114 prep_page_allowed:124 furniture_buy_block_reason:135 furniture_buy_cap:152 goods_sku_allowed:161 goods_sku_block_reason:172 active_lesson_id:178 active_step_id:182 consider_prep:188 consider_ops:201 notify_prep_state_changed:209 note_metric:216 sync_metric_absolute:232 hud_lines:243 open_review:266 _on_review_finished:282 _try_start_next:288 _prep_page_allows_start:316 _resume_lesson:323 skip_campaign:353 _trigger_ok:363 _begin_lesson:400 _on_skip_requested:427 _on_pages_finished:436 _enter_first_step:448 _activate_step:459 _maybe_attach_rating_practice_pack:480 _try_rating_perfect_deliver_tip:489 _show_perfect_deliver_tip:508 _on_perfect_deliver_tip_acked:520 _eval_active_step:534 _advance_after_step:543 _complete_lesson:556 _show_complete_modal:586 _on_complete_acked:603 purchase_subsidy_active:622 subsidize_for_cost:629 _ensure_lesson_prereqs:643 _capture_equip_skills_baseline:682 _skill_loadout_fingerprint:699 _condition_met:733 _current_for_condition:740 _cmp:843 _filters_match:859 _ensure_modal:873 _disconnect_modal_signals:880

## godot/game/scripts/tutorial/tutorial_modal.gd (213)
sig: finished:8 cancelled:9 skip_requested:10
const: UiFont:6
fn: _ready:28 is_open:56 open_pages:61 _flush_queued_open:79 _apply_open:86 close_modal:94 _paint:104 _ensure_skip_btn:132 _on_skip:149 _on_prev:157 _on_next:165 _input:178

## godot/game/scripts/ui/float_text.gd (165)
const: UiFont:8 COLOR_GOOD:10 COLOR_BAD:11 COLOR_OUTLINE:12 FONT_SIZE:14 RISE_PX:15 DURATION:17 HOLD_FRAC:18 POP_SCALE:19 STAGGER_Y:21 STACK_GROUP:22 STACK_X:24 STACK_Y:25 POOL_CAP:27
fn: spawn:34 _acquire:54 spawn_on:62 spawn_xp:72 spawn_money:78 spawn_dissat:85 spawn_rating:91 _stack_index:98 _begin:109 _recycle:138 _format:153

## godot/game/scripts/ui/hud_chrome_art.gd (238)
const: COL_CREAM:5 COL_PARCHMENT:6 COL_SAND:7 COL_SAND_DEEP:8 COL_HONEY:9 COL_HONEY_DEEP:10 COL_GOLD:11 COL_GOLD_BEVEL:12 COL_MINT:13 COL_MINT_DEEP:14 COL_CORAL:15 COL_CORAL_DEEP:16 COL_COCOA:17 COL_TAUPE:18 ASSET_PATHS:21
fn: texture:44 make_panel_stylebox:67 draw_cozy_pill:97 draw_nine_slice_2x:150 draw_nine_slice_pill:193 draw_world_tag_pill:207 draw_count_chip:215

## godot/game/scripts/ui/loading_screen.gd (178)
const: UiFont:5 PauseChrome:6 LOADING_DIR:8 VALID_EXTS:9
fn: _ready:19 is_busy:26 _build_ui:30 _collect_image_paths:95 _pick_random_texture:113 _set_progress:128 run_transition:136

## godot/game/scripts/ui/settings_actions.gd (160)
const: BgmBusScript:4
fn: _bgm:7 toggle_sfx:11 nudge_sfx_volume:20 pause_preview_sfx_volume:28 prep_toggle_sfx:32 prep_nudge_sfx_volume:37 pause_sfx_mute_label:42 pause_sfx_volume_label:46 prep_toggle_bgm:50 pause_toggle_bgm:59 nudge_bgm_volume:71 prep_nudge_bgm_volume:84 pause_preview_bgm_volume:92 pause_bgm_mute_label:99 pause_bgm_volume_label:106 prep_toggle_virtual_stick:113 pause_toggle_virtual_stick:119 camera_view_msg:124 prep_cycle_camera:134 pause_cycle_camera:140 prep_toggle_dev_hud:145 prep_set_locale:151 pause_set_locale:158

## godot/game/scripts/ui/skill_hud_chip.gd (165)
const: SkillIcons:5 UiFont:6 ICON:8 PAD:9 RING_W:10 RING_INK_W:11 PLATE:12 PLATE_EDGE:13 GOLD:14 GOLD_DIM:15 RING_INK:16
fn: _ready:34 _build:40 setup:92 set_timers:101 _process:109 _wants_gold_ring:115 _cd_progress:121 _buff_frac:130 _apply_visuals:139 _draw_ring:148

## godot/game/scripts/ui/title_screen.gd (262)
const: UiFont:7 PauseChrome:8 BG_PATH:10 STICK_DEAD:11
fn: setup:31 is_open:39 open_title:43 close_title:53 _load_bg_texture:58 _build_ui:69 _rebuild_view:128 _add_pill:156 _refresh_focus:169 _activate:193 _process:221 _step_focus:232 _unhandled_input:240

## godot/game/scripts/ui/world_tag_label.gd (81)
const: UiFont:6 HudChromeArt:7
cls: _PillBackdrop:14
fn: setup_tag:22 _ready:51 _process:56 _sync_layout:61 _recenter:72

## godot/game/scripts/ui_font.gd (165)
const: FACE:7 FACE_BOLD:8 FACE_BLACK:9 WEIGHT_REGULAR:11 WEIGHT_BOLD:12 WEIGHT_BLACK:13 SIZE_DISPLAY:16 SIZE_HEADING:17 SIZE_HEADING_SM:18 SIZE_BODY:19 SIZE_BODY_SM:20 SIZE_CAPTION:21 SIZE_MICRO:22 SIZE_UI:24 SIZE_TITLE:26 SIZE_COMPACT:28 SIZE_BUTTON:31 SIZE_BTN:33 SIZE_DENSE:35 SIZE_HERO:37 BODY:40 TITLE:41 WORLD:42 BUTTON:43 HUGE:44 OUTLINE_UI:47 OUTLINE_COMPACT:48 OUTLINE_BUTTON:49
fn: font:52 font_bold:56 font_black:60 _face_for_weight:64 fit:74 px:81 px_btn:89 apply_label:94 apply_title_bold:110 apply_button:120 apply_button_literal:136 apply_richtext:152

## godot/game/scripts/universal_cannon.gd (218)
const: Tuning:3 UiFont:4 Shot:5 RADIUS:6
fn: is_net_puppet:23 apply_net_pose:27 apply_net_ammo:31 _broadcast_ammo_state:43 capacity:54 interval:57 _ready:60 refresh:82 available_for:92 load_from:95 retrieve_to:108 reset_aim:117 _nearest:121 choose_target:144 _physics_process:158 tick_fire:171 dismiss:208

## godot/game/scripts/view3d/view3d_actors.gd (209)
const: GLB_BY_MODEL:9 FALLBACK_CLIP:30 CARRY_ANIMS:32 CARTON_GLB:33 TURN_SPEED:34 Poses:35 XRay:36
fn: model_id_of:42 has_glb:46 make:52 sync:91 _bind_feet:122 _count_steps:140 _scene:161 _find_player:167 _lock_root_motion:180

## godot/game/scripts/view3d/view3d_cartons.gd (85)
const: LayeredRestock:8 LAYOUT:11
fn: signature:21 rebuild:29 _scene:62 _fit:69

## godot/game/scripts/view3d/view3d_goods.gd (138)
const: LayeredShelf:6 VOX_PER_M:8 MAX_SLOTS:9 GLB_BY_SKU:11
fn: signature:27 rebuild:36 _find_slot:91 _board_ratio:98 _board_gap:107 _goods_scene:113 _fit:123

## godot/game/scripts/view3d/view3d_layout.gd (158)
const: Props:6 StateScript:7 Vox:8 PX:10 LIFT:11 GRID_COLOR:12 TARGET_COLOR:13 OK_COLOR:14 BAD_COLOR:15
fn: _init:24 controller_of:38 sync:49 _draw_grid:76 _sync_ghost:108 _model_id_for:129 _tint:139 _mat:151

## godot/game/scripts/view3d/view3d_mirror.gd (1051)
const: StateScript:8 Props:9 Vox:10 Goods:11 Overlays:12 Walls:13 Cartons:14 Actors:15 XRay:16 Layout:17 Perf:18 Smooth:19 Warmup:20 PX:22 RESCAN_SEC:23 WALL_H:24 SOUTH_FADE_ALPHA:26 SHADOW_MAX_LIFT_PX:28 SOUTH_FADE_SPEED:29 WALL_T:30 DOOR_W:31 CAMERA_PRESETS:33 PITCH_MIN:35 PITCH_MAX:36 PITCH_STICK_RATE:37 PITCH_STICK_DEAD:38 CAMERA_SNAP_PX:40 LATE_PRIORITY:42 AMBIENT_ENERGY:45 SUN_ENERGY:46 PERF_SECTIONS:179
fn: is_enabled:100 attach_if_enabled:117 setup:127 _build:141 _exit_tree:168 _physics_process:173 _process:182 _poll_dev_keys:215 _toggle_fps:238 _key_edge:257 _set_showing_3d:263 _env_f:284 to3:291 _build_environment:297 _build_shell:318 _build_lounge:382 _build_box_walls:404 _hide_2d_shell:416 _door_leaves_of:433 _sync_door:447 _wall_run:460 _fade_south_wall:491 _floor_texture:524 _crop_tile:539 _flat_mat:554 _hide_named:564 _hide_tree:571 _hide_item:578 _restore_2d:588 _rescan:603 _try_placeholder:676 _try_prop:706 _sync_cartons:741 _sync_goods:759 _has_sprite_below:784 _has_body_child:791 _make_sprite_proxy:798 _sync_sprites:810 _sync_actors:821 _copy_sprite:836 _is_logic_node:917 _body_of:926 _ground_of:936 _shift_of:948 _effective_z:955 _global_modulate:968 pitch_deg:982 _tick_pitch_stick:988 _right_stick_busy:1001 _sync_camera:1013 _camera_center:1038

## godot/game/scripts/view3d/view3d_overlays.gd (85)
const: PX:6
fn: sync:14 restore:57 _restore_one:62 _get_pos:73 _set_pos:81

## godot/game/scripts/view3d/view3d_perf.gd (128)
const: WINDOW_SEC:5 FRAME_SAMPLES:6
fn: set_active:23 begin:34 lap:39 frame:52 one_percent_low_fps:77 avg_frame_ms:86 sections_text:96 text:107

## godot/game/scripts/view3d/view3d_poses.gd (193)
const: FPS:10 POSES:11 OVERLAY_ON:45 ARM_BONES:46
fn: add_to:51 _pose_locals:98 _add:132 _bone:138 _short:146 _drop_tracks:155 _skeleton_path:164 _skeleton:174 _rel_basis:186

## godot/game/scripts/view3d/view3d_props.gd (121)
const: SHELF_HEIGHT:11 GLB_BY_ID:12 DOOR_GLB:21 DOOR_YAW:22 DOOR_LEAF_PREFIX:24 DOOR_SLIDE:25
fn: glb_for:30 load_scene:37 yaw_for_k:48 place_glb:63 merged_aabb:94 _local_to:114

## godot/game/scripts/view3d/view3d_smooth.gd (53)
const: SNAP_PX:10
fn: physics_tick:18 pos:32 shift:47 clear:51

## godot/game/scripts/view3d/view3d_walls.gd (136)
const: Props:8 STRAIGHT_GLB:10 CORNER_GLB:11 SCALE:13 STRAIGHT_LEN:14 STRAIGHT_FACE_Z:15 CORNER_ARM:16 HEIGHT:17 CORNER_Y:22 CORNER_XZ:23 STRAIGHT_PANEL_Z:24
fn: available:27 build:37 _run:81 _corner:101 _instance:108 _seg:120

## godot/game/scripts/view3d/view3d_warmup.gd (135)
const: Props:9 Actors:10 Goods:11 Cartons:12 Walls:13 XRay:14 FRAMES:17 SIZE:19 DEPTH:21
fn: start:30 _fill:42 _slot:70 _add_model:74 _add_fade_wall:95 _add_sprites:111 _process:132

## godot/game/scripts/view3d/view3d_xray.gd (89)
const: ALPHA:7 STENCIL_REF:8
fn: apply_to_model:12 _ghost_pass:33 add_sprite_ghost:54 sync_sprite_ghost:67

## godot/game/scripts/vox_mesh.gd (91)
const: VOXEL_METERS:5 _FACE_SHADE:7
fn: load_mesh:17 _chunk:46 _build:55 _quad:87

## godot/game/scripts/voxel_sprite.gd (470)
const: _DIR:9 _MANIFEST:10 _OUTLINE_SHADER_PATH:11 FACING_FADE_SEC:12 FACING_HYSTERESIS:14
fn: facing_count:25 facing_cardinal_stride:36 k_from_rot:43 k_from_facing:56 facing_from_k:75 k_from_facing_stable:95 is_canvas_outline_enabled:118 set_canvas_outline_enabled:125 apply_canvas_outline:131 sprite:143 animated:153 play_anim:169 _has_anim_frames:203 _anim_key_with_frames:207 apply:225 fit:239 _apply_disp:253 anchor_info:267 texture:272 has_anim:276 _kick_facing_fade:281 _key:332 _anim_tex_key:360 _sprite_frames:364 _apply_anchor:419 _read_outline_env_once:431 _is_outline_material:440 _outline_material:447 _meta:456 _anim_manifest:463

## tools/clerk-move-lab/scripts/hud.gd (50)
const: MoveTuning:3
fn: setup:16 _on_carry_changed:28 _refresh:34

## tools/clerk-move-lab/scripts/move_lab.gd (166)
const: PlayerSceneScript:3 FLOOR_SIZE:7 FLOOR_ORIGIN:8
fn: _ready:14 _process:34 _build_floor:46 _build_walls:67 _build_restock:77 _build_shelves:83 _build_dirt:93 _make_player:113 _box_body:140 _caption:159

## tools/clerk-move-lab/scripts/move_tuning.gd (34)
const: STR:5 AGI:6 CARRY_CAP_ITEMS:9 WALK_SPEED:11 RUN_SPEED_MULT:12 DASH_DISTANCE:13 DASH_TIME:14 RUN_HOLD_THRESHOLD:15 STAMINA_MAX:17 RUN_STAMINA_PER_SEC:18 DASH_STAMINA_COST:19 STAMINA_REGEN_PER_SEC:20 STAMINA_REGEN_DELAY:21 OVERWEIGHT_AT_CAP_MULT:23 OVERWEIGHT_OVER_CAP_MULT:24 DIRT_MULT:25 SPEED_MAX_MULT:26 SPEED_FLOOR:27
fn: agi_mult:29 stamina_max:33

## tools/clerk-move-lab/scripts/player.gd (176)
sig: state_changed:5 stats_changed:6
const: MoveTuning:3
fn: _ready:26 _unhandled_input:32 _physics_process:44 current_speed:60 current_state:64 speed_mult:74 _move_axis:85 _tick_move:95 _try_dash:122 _tick_dash:138 _regen:150 _emit_state:159 _update_visuals:166

## tools/clerk_anim_whitelist_check.gd (58)
const: ClerkScript:5 Vox:6 ALL:7 EXPECT:8
fn: _ready:16 _run:20 _need:56

## tools/cold_layered_check.gd (37)
const: LayeredShelf:4
fn: _ready:7 _run:11 _need:35

## tools/cooked_stall_check.gd (120)
const: StallScript:5 Tuning:6 GameStateScript:7
fn: _ready:10 _run:14 _host_script:97 _guest_script:106 receive_stall_craft:110 _need:118

## tools/dark_side_check.gd (444)
const: PlayerScript:5 Skills:6 Tuning:7 DarkSide:8 CustomerScript:9 StateScript:10 DemoScript:11 Fundraise:12 PrepPages:13 PrepMenu:14 Skills:418
fn: _ready:19 _run:23 _check_catalog:41 _check_levels:56 _check_registers:80 _check_guest:113 _check_pool:197 _check_cast_cd:258 _reparent:278 _guest:285 _host:300 _body_at:308 _register_at:315 _lock_player:323 _stats:331 _need:339 _host_script:344 asking_early_close:354 world_delta:356 customer_move_mult:358 spawn_loot_inplace:360 _on_paid:362 find_path:365 _register_script:372 back_position:378 ready_customer:380 dequeue:382 _payer_script:391 payout_total:396 finish_paid:398 _player_stub_script:405 _stats_script:415 loadout:423 ult_skill:429 _cast_host_script:436 cast_dark_side:440

## tools/difficulty_check.gd (67)
const: Tuning:5 StateScript:6 CustomerScript:7
cls: EasyHost:10 NormalHost:15
fn: _ready:20 _run:24 _need:65

## tools/elite_clerk_ops_check.gd (213)
const: ClerkScript:5 EliteClerkCatalog:6 Vox:7
fn: _ready:10 _run:14 _host_script:124 _ready:133 asking_early_close:138 cutscene_freezes_actors:140 thieves:142 set_thieves:144 dirts:146 seat_locks_register:148 restock_for:150 restock_holds:152 shelf_stand:154 sync_stock:156 note_clean:158 record_caught:160 _on_paid:162 customer_move_mult:164 find_path:166 _register_script:173 ready_customer:177 set_ready:179 back_position:181 _thief_script:188 is_active_thief:191 in_fight:193 _guest_script:200 blocks_auto_checkout:204 _need:211

## tools/elite_guest_cannon_check.gd (158)
const: Cannon:3 Shot:4 Skills:5 Tuning:6 StateScript:7 Sheet:8
cls: LiveHost:10 Guest:19
fn: need:46 flights:50 finish_flights:57 make_guest:61 _ready:69 run:72

## tools/elite_guest_specialist_check.gd (128)
const: Specialist:3 Skills:4 Tuning:5 StateScript:6
cls: LiveHost:8 TestPlayer:17 Guest:24
fn: need:51 make_guest:56 _ready:66 run:70

## tools/guest_sniper_check.gd (210)
const: PlayerScript:5 Skills:6 Tuning:7 Skills:121 Tuning:160
fn: _ready:10 _run:14 _guest:97 _need:107 _stats_with_guest_sniper:112 _stats_script:118 loadout:122 ult_skill:126 _guest_script:133 can_receive_delivery:139 accept_toss_box:141 _host_script:157 _sniper_guest_for:165 _guest_wants_sku:184 _resolve_sniper_guest_landing:193 _place_dropped_box:206

## tools/hold-to-act-lab/scripts/act_lab.gd (162)
const: Tuning:4 PlayerScript:5 StationScript:6 ShelfScript:7 FLOOR_SIZE:9 FLOOR_ORIGIN:10
fn: _ready:15 _paint_bg:36 _build_floor:46 _build_walls:67 _build_restock:77 _build_shelves:87 _make_player:105 _setup_box:130 _obstacle:148 _caption:154

## tools/hold-to-act-lab/scripts/act_tuning.gd (27)
const: AGI_DEFAULT:5 STR:6 CARRY_CAP:7 BOX_SIZE:8 SHELF_CAP:9 WALK_SPEED:10 INTERACT_RANGE:11 FACE_DOT:12 RESTOCK_SECONDS_AT_10:15 SKUS:17 SKU_COLORS:18
fn: restock_seconds:25

## tools/hold-to-act-lab/scripts/hud.gd (65)
const: Tuning:3
fn: setup:16 _on_agi:28 _on_log:33 _refresh:41

## tools/hold-to-act-lab/scripts/loading_circle.gd (22)
fn: _process:7 _draw:12

## tools/hold-to-act-lab/scripts/player.gd (181)
sig: stats_changed:6 log_line:7
const: Tuning:3 CircleScript:4
fn: _ready:23 _unhandled_input:30 _physics_process:41 _move:51 _update_target:69 _tick_action:92 _try_pickup:108 _tick_restock:125 _complete_restock:148 _reset_hold:161 _try_sku_hotkey:168

## tools/hold-to-act-lab/scripts/shelf.gd (32)
const: Tuning:3
fn: add_item:12 _refresh:21

## tools/hold-to-act-lab/scripts/station.gd (15)
const: Tuning:3
fn: _process:10

## tools/interact_glow_check.gd (265)
const: PlayerScript:5 ShelfScript:6 CashierScript:7 RestockScript:8 Vox:9
fn: _ready:12 _run:17 _set_targets:197 _shot:204 _aim:212 _has_glow:217 _need:221 _host_script:226 _state_script:233 _payer_script:240 _thief_script:247 _guest_script:254 _drop_script:261

## tools/j1_perf_probe.gd (164)
const: SAMPLE_SEC:8 WARMUP_SEC:9 LOAD_SAMPLE_SEC:10
fn: _initialize:13 _want_load:17 _run:24 _force_load:116 _find_host:153

## tools/merchant_check.gd (364)
const: Merchant:3 Items:4 DaySettle:5 ThemeStores:6
cls: TestState:8 PrepHost:21
fn: check:27 _ready:33 check_multiple_trips:107 check_max_shop_capacity:167 check_scenario_nine_dispatch:186 check_manual_closeout:215 check_rolls:259 check_specialties:286 check_prep:306 choose_prep_row:355

## tools/ops_fishing_check.gd (92)
const: TankScript:5 GameStateScript:6 FishingTaro:7 Tuning:8
fn: _ready:11 _run:15 _host_script:81 _need:90

## tools/portal_pair_check.gd (87)
const: PortalScript:5
fn: _ready:8 _run:12 _link:63 _need:85

## tools/quick_swallow_check.gd (163)
const: Player:3 Shelf:4 Skills:5 Sheet:6 RestockPoint:7 Tuning:8 GameState:9
cls: StockState:12 GameNode:27 RestockSource:31
fn: need:47 make_player:52 _ready:69 run:73

## tools/self_cashier_furniture_check.gd (141)
const: ScoScript:5 Tuning:6
fn: _ready:9 _run:13 _host_script:101 asking_early_close:106 _on_paid:108 _guest_script:115 is_at_register:122 payout_total:124 finish_paid:126 cancel_pay:128 gain_dissat:130 blocks_auto_checkout:132 _need:139

## tools/self_checkout_check.gd (249)
const: Cashier:3 Skills:4 Tuning:5 Player:6 Customer:7 RatingRules:8
cls: Host:10 LiveHost:20 Guest:26
fn: need:38 guest:42 _ready:48 run:52

## tools/self_service_operation_check.gd (122)
const: Skills:3 Tuning:4 GameState:5 Demo:6 Shelf:7 Cashier:8 Customer:9
cls: LiveDemo:11 ResumeHost:17 ReadyGuest:22
fn: need:28 _ready:32 run:35

## tools/shadow_clone_check.gd (406)
const: PlayerScript:5 Skills:6 Tuning:7 DarkSide:8 ShadowCloneCast:9 ShadowCloneScript:10 CustomerScript:11 StateScript:12 DemoScript:13 PrepPages:14 PrepMenu:15 Skills:377
fn: _ready:20 _run:24 _check_catalog:42 _check_levels:63 _check_spawn:88 _check_clone:111 _check_cast:163 _check_hits:224 _freeze_clones:277 _reparent:282 _guest:289 _host:304 _register_at:312 _stats:320 _need:331 _host_script:336 asking_early_close:344 spawn_loot_inplace:346 find_path:348 _register_script:355 back_position:361 ready_customer:363 dequeue:365 _stats_script:374 loadout:383 ult_skill:389 has_flag:391 _cast_host_script:398 cast_shadow_clone:402

## tools/shelf_cannon_check.gd (166)
const: Cannon:2 Shot:3 Shelf:4 Skills:5 Tuning:6 Sheet:7
cls: LiveHost:9 TestPlayer:17
fn: need:25 flights:29 finish_flights:36 make_shelf:40 _ready:48 run:51

## tools/shelf_sniper_check.gd (175)
const: PlayerScript:5 ShelfScript:6 Skills:7 Skills:116
fn: _ready:10 _run:14 _need:102 _stats_with_sniper:107 _stats_script:113 loadout:117 ult_skill:121 _host_script:128 _sniper_shelf_for:136 _resolve_sniper_landing:157 _place_dropped_box:166 _index_shelf:168

## tools/skill_cast_check.gd (98)
const: PlayerScript:4 Skills:5
fn: _ready:8 _run:12 _short_open:90 _need:96

## tools/skill_scenario_check.gd (128)
const: StateScript:5
fn: _ready:8 _run:12 _expect:126

## tools/south_wall_fade_check.gd (152)
const: WorldBuildScript:5 FadeScript:6 Vox:7
fn: _ready:10 _run:15 _finish:138 _host_script:148

## tools/store_door_check.gd (106)
const: DoorScript:5 Vox:6
fn: _ready:9 _run:14 _host_script:102

## tools/thief_sniper_check.gd (185)
const: PlayerScript:5 Skills:6 Tuning:7 Skills:114 Tuning:146
fn: _ready:10 _run:14 _thief:91 _need:100 _stats_with_thief_sniper:105 _stats_script:111 loadout:118 ult_skill:122 _thief_script:129 is_active_thief:134 ko_box_hit_and_flee:136 _host_script:143 register_thief:151 thieves:153 _sniper_thief_for:155 _resolve_sniper_thief_landing:168 _place_dropped_box:181

## tools/universal_cannon_check.gd (248)
const: Cannon:2 Shot:3 Shelf:4 Skills:5 Tuning:6 Sheet:7
cls: LiveHost:9 TestPlayer:17 Guest:21
fn: need:47 make_guest:51 flights:59 finish_flights:66 _ready:70 run:73

## tools/view3d_shot.gd (193)
const: OUT_DIR:6
fn: _ready:55 _process:64 _tap_key:144 _give_boxes:165 _stock_shelves:175

## tools/voxel_canvas_outline_check.gd (51)
const: Vox:5
fn: _ready:8 _run:12

## tools/xbox_pad_check.gd (101)
fn: _ready:5 _run:10 _need:81 _feed_btn:86 _feed_axis:95
