"""
AC Physics Swap 4.0
-------------------
Tab 1 - Physics swap: copy the physics groups you tick from one Assetto Corsa car
        (car 1, the donor) onto another car (car 2) - or onto a CLONE of car 2 -
        while keeping car 2's geometry (GRAPHICS_OFFSET, GRAPHICS_PITCH_ROTATION,
        WHEELBASE, CG_LOCATION, [GRAPHICS_OFFSETS]) and, optionally, its track
        width, cockpit camera and model-linked files. Optional rename.
Tab 2 - Engine library: save a car's engine (optionally with its sound), apply it to any car.
Tab 3 - Tyre library: save a car's tyres (tyres.ini + its .lut curves), apply to any car.

Cars that only have data.acd are unpacked automatically (the original is never changed;
the receiving car's data.acd is renamed so the game reads the new data folder).
Every change to a car is backed up first and can be restored.
English / Russian - button in the top right corner.
"""
import os
import re
import sys
import json
import shutil
import fnmatch
import struct
import datetime
import threading
import queue

APP_NAME = "AC Physics Swap"
APP_VERSION = "4.4"

# =============================================================================
# Translations
# =============================================================================
LANG = ["en"]

STR = {
    "en": {
        "lang_btn": "Русский",
        # sidebar
        "nav.swap": "Swap physics",
        "nav.engines": "Engines",
        "nav.tyres": "Tyres",
        "nav.backups": "Backups",
        "game_folder": "GAME FOLDER",
        "change": "Change",
        "folder_ok": "✓  %d cars found",
        "folder_bad": "✗  Not found - click Change",
        "pick_root": "Pick your assettocorsa folder",
        # swap page
        "swap.title": "Swap physics",
        "swap.sub": "Make one car drive exactly like another, while it keeps its own looks.",
        "card.donor": "1   COPY THE DRIVING OF",
        "card.donor_hint": "the car whose driving you want",
        "card.body": "2   ONTO THIS CAR",
        "card.body_hint": "the car that gets the new driving",
        "choose_car": "Choose a car…",
        "change_car": "Change",
        "badge.ready": "●  Ready",
        "badge.packed": "●  Packed (data.acd) - unpacked automatically",
        "step3": "3   WHAT TO COPY",
        "preset.all": "Everything",
        "preset.all_d": "The whole driving feel.\nRecommended.",
        "preset.engine": "Engine & gearbox",
        "preset.engine_d": "Power, sound,\ngears and drive type.",
        "preset.handling": "Handling",
        "preset.handling_d": "Suspension, tyres, steering,\nbrakes, aero and weight.",
        "preset.custom": "Pick myself",
        "preset.custom_d": "Tick exactly the\nparts you want.",
        "step4": "4   WHAT SHOULD HAPPEN",
        "res.inplace": "Change %s",
        "res.inplace_d": "A backup is made first.\nUndo anytime on the Backups page.",
        "res.clone": "Make a new car",
        "res.clone_d": "%s stays exactly as it is.\nThe new car shows up in your car list.",
        "car2": "car 2",
        "car1": "car 1",
        "clone_name_lbl": "Name of the new car:",
        "new_name_lbl": "New name in game (optional):",
        "more_show": "▸  More options",
        "more_hide": "▾  More options",
        "keep.geometry": "Keep %s's body & wheel position",
        "keep.track": "Keep %s's track width (wheels stay inside the body)",
        "keep.camera": "Keep %s's cockpit view & driver position",
        "keep.visual": "Keep %s's lights, dashboard & mirrors",
        "tip.geometry": "car.ini: GRAPHICS_OFFSET, GRAPHICS_PITCH_ROTATION\nsuspensions.ini: WHEELBASE, CG_LOCATION, [GRAPHICS_OFFSETS],\n[FRONT]/[REAR] BASEY + BASE_R_OFFSET",
        "tip.track": "suspensions.ini: [FRONT]/[REAR] TRACK and RIM_OFFSET",
        "tip.camera": "car.ini [GRAPHICS] and driver3d.ini",
        "tip.visual": "lights, dash instruments, mirrors, colliders, LODs, wipers...",
        "sum.need_both": "Choose both cars to continue.",
        "sum.inplace": "%s will drive like the %s.",
        "sum.clone": "A new car “%s” is made. It looks like the %s and drives like the %s.",
        "sum.parts_all": "Everything about the driving is copied.",
        "sum.parts": "Only this is copied: %s.",
        "sum.nothing": "Nothing is ticked to copy - tick something in step 3.",
        "sum.keeps": "It keeps its own body position, track width, cockpit view and lights.",
        "sum.keeps_some": "Some of its looks settings come from the %s (see More options).",
        "sum.backup": "A backup is made first.",
        "sum.original": "The original %s is not touched.",
        "sum.need_name": "Type a name for the new car.",
        "go": "Swap physics  ➜",
        "working": "Working…",
        # chooser
        "pick.title": "Choose a car",
        "pick.type": "Type to search:",
        "pick.ok": "Choose",
        "pick.cancel": "Cancel",
        "pick.count": "%d cars",
        "packed_tag": "   [packed]",
        # libraries
        "lib.title.engines": "Engines",
        "lib.sub.engines": "Save an engine from any car, then put it in any other car.",
        "lib.title.tyres": "Tyres",
        "lib.sub.tyres": "Save a tyre set from any car, then put it on any other car.",
        "lib.save.engines": "+  Save an engine from a car",
        "lib.save.tyres": "+  Save tyres from a car",
        "lib.saved.engines": "SAVED ENGINES",
        "lib.saved.tyres": "SAVED TYRE SETS",
        "lib.empty.engines": "No engines saved yet.\n\nClick “Save an engine from a car” to start.",
        "lib.empty.tyres": "No tyre sets saved yet.\n\nClick “Save tyres from a car” to start.",
        "lib.pick": "Pick one on the left to see it here.",
        "lib.from": "From:  %s",
        "lib.sound_yes": "♪  Includes the engine sound",
        "lib.sound_no": "No sound saved",
        "lib.saved_on": "Saved:  %s",
        "lib.put.engines": "Put this engine in a car…",
        "lib.put.tyres": "Put these tyres on a car…",
        "lib.use_sound": "Also change the engine sound",
        "lib.delete": "Delete",
        "lib.open": "Open library folder",
        "lib.tyres_note": "Only tyre physics is stored - the wheels' 3D look stays the car's own.",
        "dlg.save_title": "Save to library",
        "dlg.name": "Name:",
        "dlg.with_sound": "Include the engine sound",
        "dlg.save": "Save",
        # backups
        "bk.title": "Backups",
        "bk.sub": "Every change makes a backup first. Pick a car to undo a change.",
        "bk.cars": "CARS WITH BACKUPS",
        "bk.none": "No backups yet.\n\nThey appear here after your first swap.",
        "bk.pick": "Pick a car on the left.",
        "bk.list": "BACKUPS OF %s",
        "bk.restore": "Restore this backup",
        "bk.delete": "Delete backup",
        "bk.confirm_restore": "Put “%s” back to how it was before the change on %s?",
        "bk.confirm_delete": "Delete the backup from %s?\n\nThis can't be undone.",
        "bk.what": "Before: %s",
        "bk.unknown": "a change",
        "bk.count": "%d backups",
        "bk.everything": "everything",
        # status strip
        "status.ready": "Ready.",
        "details_show": "Details ▴",
        "details_hide": "Details ▾",
        # groups
        "g.engine": "Engine",
        "g.sound": "Engine sound",
        "g.transmission": "Drive type & diff",
        "g.gearbox": "Gearbox & clutch",
        "g.suspension": "Suspension",
        "g.steering": "Steering",
        "g.mass": "Weight",
        "g.inertia": "Inertia",
        "g.tyres": "Tyres",
        "g.brakes": "Brakes",
        "g.aero": "Aero",
        "g.electronics": "Electronics (ABS/TC/ERS)",
        "g.fuel": "Fuel",
        "g.setup": "Setup limits",
        "g.ai": "AI driving",
        "g.damage": "Damage",
        "g.other": "Everything else",
        # messages
        "m.same_car": "Pick two different cars.",
        "m.no_groups": "Nothing is ticked to copy.",
        "m.no_root": "Can't find content\\cars in that folder. Pick your 'assettocorsa' folder.",
        "m.busy": "Please wait, the previous job is still running.",
        "m.confirm_swap": "Make %s drive like the %s?\n\nA backup is made first, so you can undo it.",
        "m.confirm_clone": "Make a new car “%s”?\n\nIt looks like the %s and drives like the %s.",
        "m.ask_unpack": "“%s” is packed (data.acd only).\n\nUnpack it automatically? The original data.acd is not changed.",
        "m.cancel_unpack": "Cancelled: '%s' can't be used without unpacking.",
        "m.done_swap": "Done! Start the game and pick “%s”.",
        "m.failed": "Something went wrong:\n%s\n\nThe car was left as it was.",
        "m.restored": "Restored. The car is back to how it was.",
        "m.lib_exists_engines": "An engine called “%s” is already saved. Replace it?",
        "m.lib_exists_tyres": "A tyre set called “%s” is already saved. Replace it?",
        "m.lib_saved": "Saved “%s”.",
        "m.lib_applied": "Done! “%s” is now on the %s.",
        "m.lib_confirm_apply": "Put “%s” on the %s?\n\nA backup is made first.",
        "m.lib_confirm_delete": "Delete “%s” from the library?",
        "m.need_name": "Type a name first.",
        "m.choose_root": "First tell the app where Assetto Corsa is: click Change at the bottom left.",
        # log (used by the engine code)
        "log.found": "Found %d cars.",
        "log.head": "=== Swapping physics: %s  ->  %s ===",
        "log.groups": "Copying: %s",
        "log.unpacked": "Unpacked data.acd of '%s' (%d files).",
        "log.backup": "Backed up '%s' to %s",
        "log.acd": "Renamed data.acd so the game reads the new data folder.",
        "log.clone": "Created new car '%s' (folder %s).",
        "log.rename": "In-game name set to '%s'.",
        "log.done": "DONE.",
        "log.restored": "Restored '%s' from %s.",
        "log.sound": "Engine sound from '%s' installed (bank renamed to %s.bank).",
        "log.sound_none": "  ! No sound found for '%s' (needs sfx\\*.bank + GUIDs.txt) - sound not changed.",
        "log.sound_official": "  ! '%s' is an official car: its sound is also listed in content\\sfx\\GUIDs.txt, the new sound may not be used.",
        "log.lib_saved": "Saved %s '%s' to the library (%d files%s).",
        "log.lib_head": "=== Putting %s '%s' on %s ===",
        "log.with_sound": ", with sound",
    },
    "ru": {
        "lang_btn": "English",
        "nav.swap": "Замена физики",
        "nav.engines": "Двигатели",
        "nav.tyres": "Шины",
        "nav.backups": "Резервные копии",
        "game_folder": "ПАПКА ИГРЫ",
        "change": "Изменить",
        "folder_ok": "✓  Найдено машин: %d",
        "folder_bad": "✗  Не найдена - нажмите «Изменить»",
        "pick_root": "Выберите папку assettocorsa",
        "swap.title": "Замена физики",
        "swap.sub": "Одна машина будет ездить точно как другая, сохраняя свой внешний вид.",
        "card.donor": "1   ВЗЯТЬ ПОВЕДЕНИЕ У",
        "card.donor_hint": "машина, чьё поведение вы хотите",
        "card.body": "2   ПЕРЕНЕСТИ НА",
        "card.body_hint": "машина, которая получит новое поведение",
        "choose_car": "Выбрать машину…",
        "change_car": "Изменить",
        "badge.ready": "●  Готово",
        "badge.packed": "●  Упакована (data.acd) - распакуется автоматически",
        "step3": "3   ЧТО КОПИРОВАТЬ",
        "preset.all": "Всё",
        "preset.all_d": "Всё поведение машины.\nРекомендуется.",
        "preset.engine": "Двигатель и КПП",
        "preset.engine_d": "Мощность, звук,\nпередачи и привод.",
        "preset.handling": "Управляемость",
        "preset.handling_d": "Подвеска, шины, руль,\nтормоза, аэро и масса.",
        "preset.custom": "Выбрать самому",
        "preset.custom_d": "Отметьте только\nнужные части.",
        "step4": "4   ЧТО СДЕЛАТЬ",
        "res.inplace": "Изменить: %s",
        "res.inplace_d": "Сначала делается копия.\nОтменить можно в «Резервных копиях».",
        "res.clone": "Создать новую машину",
        "res.clone_d": "%s остаётся как есть.\nНовая машина появится в списке.",
        "car2": "машина 2",
        "car1": "машина 1",
        "clone_name_lbl": "Имя новой машины:",
        "new_name_lbl": "Новое имя в игре (необязательно):",
        "more_show": "▸  Дополнительно",
        "more_hide": "▾  Дополнительно",
        "keep.geometry": "Сохранить положение кузова и колёс (%s)",
        "keep.track": "Сохранить ширину колеи (%s) - колёса не торчат из кузова",
        "keep.camera": "Сохранить вид из кокпита и посадку пилота (%s)",
        "keep.visual": "Сохранить фары, приборы и зеркала (%s)",
        "tip.geometry": "car.ini: GRAPHICS_OFFSET, GRAPHICS_PITCH_ROTATION\nsuspensions.ini: WHEELBASE, CG_LOCATION, [GRAPHICS_OFFSETS],\n[FRONT]/[REAR] BASEY + BASE_R_OFFSET",
        "tip.track": "suspensions.ini: [FRONT]/[REAR] TRACK и RIM_OFFSET",
        "tip.camera": "car.ini [GRAPHICS] и driver3d.ini",
        "tip.visual": "фары, приборы, зеркала, коллайдеры, LOD, дворники...",
        "sum.need_both": "Выберите обе машины, чтобы продолжить.",
        "sum.inplace": "%s будет ездить как %s.",
        "sum.clone": "Будет создана новая машина «%s». Выглядит как %s, ездит как %s.",
        "sum.parts_all": "Копируется всё поведение машины.",
        "sum.parts": "Копируется только: %s.",
        "sum.nothing": "Ничего не отмечено - отметьте что-нибудь в шаге 3.",
        "sum.keeps": "Положение кузова, колея, вид из кокпита и фары остаются свои.",
        "sum.keeps_some": "Часть настроек внешнего вида берётся у %s (см. «Дополнительно»).",
        "sum.backup": "Сначала делается резервная копия.",
        "sum.original": "Оригинал (%s) не меняется.",
        "sum.need_name": "Введите имя новой машины.",
        "go": "Заменить физику  ➜",
        "working": "Выполняется…",
        "pick.title": "Выбор машины",
        "pick.type": "Поиск:",
        "pick.ok": "Выбрать",
        "pick.cancel": "Отмена",
        "pick.count": "машин: %d",
        "packed_tag": "   [упакована]",
        "lib.title.engines": "Двигатели",
        "lib.sub.engines": "Сохраните двигатель любой машины и поставьте его на любую другую.",
        "lib.title.tyres": "Шины",
        "lib.sub.tyres": "Сохраните шины любой машины и поставьте их на любую другую.",
        "lib.save.engines": "+  Сохранить двигатель машины",
        "lib.save.tyres": "+  Сохранить шины машины",
        "lib.saved.engines": "СОХРАНЁННЫЕ ДВИГАТЕЛИ",
        "lib.saved.tyres": "СОХРАНЁННЫЕ ШИНЫ",
        "lib.empty.engines": "Пока нет сохранённых двигателей.\n\nНажмите «Сохранить двигатель машины».",
        "lib.empty.tyres": "Пока нет сохранённых шин.\n\nНажмите «Сохранить шины машины».",
        "lib.pick": "Выберите элемент слева.",
        "lib.from": "Источник:  %s",
        "lib.sound_yes": "♪  Со звуком двигателя",
        "lib.sound_no": "Без звука",
        "lib.saved_on": "Сохранено:  %s",
        "lib.put.engines": "Поставить двигатель на машину…",
        "lib.put.tyres": "Поставить шины на машину…",
        "lib.use_sound": "Также заменить звук двигателя",
        "lib.delete": "Удалить",
        "lib.open": "Открыть папку библиотеки",
        "lib.tyres_note": "Хранится только физика шин - внешний вид колёс остаётся от машины.",
        "dlg.save_title": "Сохранить в библиотеку",
        "dlg.name": "Имя:",
        "dlg.with_sound": "Сохранить звук двигателя",
        "dlg.save": "Сохранить",
        "bk.title": "Резервные копии",
        "bk.sub": "Перед каждым изменением делается копия. Выберите машину, чтобы отменить изменение.",
        "bk.cars": "МАШИНЫ С КОПИЯМИ",
        "bk.none": "Копий пока нет.\n\nОни появятся после первой замены.",
        "bk.pick": "Выберите машину слева.",
        "bk.list": "КОПИИ: %s",
        "bk.restore": "Восстановить эту копию",
        "bk.delete": "Удалить копию",
        "bk.confirm_restore": "Вернуть «%s» к состоянию до изменения %s?",
        "bk.confirm_delete": "Удалить копию от %s?\n\nЭто нельзя отменить.",
        "bk.what": "До: %s",
        "bk.unknown": "изменение",
        "bk.count": "копий: %d",
        "bk.everything": "всё",
        "status.ready": "Готово к работе.",
        "details_show": "Подробнее ▴",
        "details_hide": "Подробнее ▾",
        "g.engine": "Двигатель",
        "g.sound": "Звук двигателя",
        "g.transmission": "Привод и дифференциал",
        "g.gearbox": "КПП и сцепление",
        "g.suspension": "Подвеска",
        "g.steering": "Руль",
        "g.mass": "Масса",
        "g.inertia": "Инерция",
        "g.tyres": "Шины",
        "g.brakes": "Тормоза",
        "g.aero": "Аэродинамика",
        "g.electronics": "Электроника (ABS/TC/ERS)",
        "g.fuel": "Топливо",
        "g.setup": "Пределы настроек",
        "g.ai": "ИИ",
        "g.damage": "Повреждения",
        "g.other": "Всё остальное",
        "m.same_car": "Выберите две разные машины.",
        "m.no_groups": "Ничего не отмечено для копирования.",
        "m.no_root": "В этой папке нет content\\cars. Выберите папку 'assettocorsa'.",
        "m.busy": "Подождите, предыдущая операция ещё выполняется.",
        "m.confirm_swap": "%s будет ездить как %s?\n\nСначала делается копия, всё можно отменить.",
        "m.confirm_clone": "Создать новую машину «%s»?\n\nВыглядит как %s, ездит как %s.",
        "m.ask_unpack": "«%s» упакована (только data.acd).\n\nРаспаковать автоматически? Оригинальный data.acd не меняется.",
        "m.cancel_unpack": "Отменено: '%s' нельзя использовать без распаковки.",
        "m.done_swap": "Готово! Запустите игру и выберите «%s».",
        "m.failed": "Что-то пошло не так:\n%s\n\nМашина осталась без изменений.",
        "m.restored": "Восстановлено. Машина такая же, как была.",
        "m.lib_exists_engines": "Двигатель «%s» уже сохранён. Заменить?",
        "m.lib_exists_tyres": "Шины «%s» уже сохранены. Заменить?",
        "m.lib_saved": "Сохранено: «%s».",
        "m.lib_applied": "Готово! «%s» теперь на %s.",
        "m.lib_confirm_apply": "Поставить «%s» на %s?\n\nСначала делается копия.",
        "m.lib_confirm_delete": "Удалить «%s» из библиотеки?",
        "m.need_name": "Сначала введите имя.",
        "m.choose_root": "Сначала укажите папку Assetto Corsa: нажмите «Изменить» внизу слева.",
        "log.found": "Найдено машин: %d.",
        "log.head": "=== Замена физики: %s  ->  %s ===",
        "log.groups": "Копируем: %s",
        "log.unpacked": "Распакован data.acd машины '%s' (файлов: %d).",
        "log.backup": "Копия '%s': %s",
        "log.acd": "data.acd переименован, чтобы игра читала новую папку data.",
        "log.clone": "Создана новая машина '%s' (папка %s).",
        "log.rename": "Имя в игре: '%s'.",
        "log.done": "ГОТОВО.",
        "log.restored": "'%s' восстановлена из %s.",
        "log.sound": "Установлен звук двигателя от '%s' (банк переименован в %s.bank).",
        "log.sound_none": "  ! Звук для '%s' не найден (нужны sfx\\*.bank + GUIDs.txt) - звук не изменён.",
        "log.sound_official": "  ! '%s' - официальная машина: её звук также указан в content\\sfx\\GUIDs.txt, новый звук может не работать.",
        "log.lib_saved": "%s '%s' сохранён в библиотеку (файлов: %d%s).",
        "log.lib_head": "=== Ставим %s '%s' на %s ===",
        "log.with_sound": ", со звуком",
    },
}

LANG_NAMES = [("en", "English"), ("fr", "Français"), ("es", "Español"), ("ru", "Русский")]

STR["en"].update({
    "nav.settings": "Settings",
    "set.title": "Settings",
    "set.sub": "Choose the language and the colours of the app.",
    "set.lang": "LANGUAGE",
    "set.theme": "COLOUR THEME",
    "set.custom": "YOUR OWN COLOURS",
    "set.custom_d": "Click a colour to change it. You see the change straight away.",
    "set.reset": "Reset to the theme's colours",
    "set.pick_title": "Pick a colour",
    "col.accent": "Accent - buttons and highlights",
    "col.bg": "Background",
    "col.panel": "Panels and cards",
    "col.fg": "Text",
    "theme.ember": "Ember", "theme.ocean": "Ocean", "theme.forest": "Forest",
    "theme.violet": "Violet", "theme.gold": "Midnight gold", "theme.red": "Racing red",
    "theme.light": "Light", "theme.custom": "Custom",
})
STR["ru"].update({
    "nav.settings": "Настройки",
    "set.title": "Настройки",
    "set.sub": "Выберите язык и цвета приложения.",
    "set.lang": "ЯЗЫК",
    "set.theme": "ЦВЕТОВАЯ ТЕМА",
    "set.custom": "СВОИ ЦВЕТА",
    "set.custom_d": "Нажмите на цвет, чтобы изменить его. Изменения видны сразу.",
    "set.reset": "Вернуть цвета темы",
    "set.pick_title": "Выберите цвет",
    "col.accent": "Акцент - кнопки и выделение",
    "col.bg": "Фон",
    "col.panel": "Панели и карточки",
    "col.fg": "Текст",
    "theme.ember": "Угли", "theme.ocean": "Океан", "theme.forest": "Лес",
    "theme.violet": "Фиолетовая", "theme.gold": "Полночное золото", "theme.red": "Гоночный красный",
    "theme.light": "Светлая", "theme.custom": "Своя",
})

STR["fr"] = {
    "lang_btn": "Langue",
    "nav.swap": "Échange de physique",
    "nav.engines": "Moteurs",
    "nav.tyres": "Pneus",
    "nav.backups": "Sauvegardes",
    "nav.settings": "Paramètres",
    "game_folder": "DOSSIER DU JEU",
    "change": "Modifier",
    "folder_ok": "✓  %d voitures trouvées",
    "folder_bad": "✗  Introuvable - cliquez sur Modifier",
    "pick_root": "Choisissez votre dossier assettocorsa",
    "swap.title": "Échange de physique",
    "swap.sub": "Une voiture se conduit exactement comme une autre, tout en gardant son propre look.",
    "card.donor": "1   COPIER LA CONDUITE DE",
    "card.donor_hint": "la voiture dont vous voulez la conduite",
    "card.body": "2   SUR CETTE VOITURE",
    "card.body_hint": "la voiture qui reçoit la nouvelle conduite",
    "choose_car": "Choisir une voiture…",
    "change_car": "Changer",
    "badge.ready": "●  Prête",
    "badge.packed": "●  Compressée (data.acd) - décompressée automatiquement",
    "step3": "3   QUOI COPIER",
    "preset.all": "Tout",
    "preset.all_d": "Tout le comportement.\nRecommandé.",
    "preset.engine": "Moteur et boîte",
    "preset.engine_d": "Puissance, son,\nrapports et transmission.",
    "preset.handling": "Tenue de route",
    "preset.handling_d": "Suspension, pneus, direction,\nfreins, aéro et poids.",
    "preset.custom": "Choisir moi-même",
    "preset.custom_d": "Cochez exactement\nce que vous voulez.",
    "step4": "4   QUE FAIRE",
    "res.inplace": "Modifier %s",
    "res.inplace_d": "Une sauvegarde est faite d'abord.\nAnnulable à tout moment dans Sauvegardes.",
    "res.clone": "Créer une nouvelle voiture",
    "res.clone_d": "%s reste exactement comme elle est.\nLa nouvelle voiture apparaît dans votre liste.",
    "car2": "voiture 2",
    "car1": "voiture 1",
    "clone_name_lbl": "Nom de la nouvelle voiture :",
    "new_name_lbl": "Nouveau nom dans le jeu (facultatif) :",
    "more_show": "▸  Plus d'options",
    "more_hide": "▾  Plus d'options",
    "keep.geometry": "Garder la position de la carrosserie et des roues (%s)",
    "keep.track": "Garder la voie (%s) - les roues restent dans la carrosserie",
    "keep.camera": "Garder la vue cockpit et la position du pilote (%s)",
    "keep.visual": "Garder les phares, le tableau de bord et les rétros (%s)",
    "tip.geometry": "car.ini : GRAPHICS_OFFSET, GRAPHICS_PITCH_ROTATION\nsuspensions.ini : WHEELBASE, CG_LOCATION, [GRAPHICS_OFFSETS],\n[FRONT]/[REAR] BASEY + BASE_R_OFFSET",
    "tip.track": "suspensions.ini : [FRONT]/[REAR] TRACK et RIM_OFFSET",
    "tip.camera": "car.ini [GRAPHICS] et driver3d.ini",
    "tip.visual": "phares, instruments, rétroviseurs, colliders, LOD, essuie-glaces...",
    "sum.need_both": "Choisissez les deux voitures pour continuer.",
    "sum.inplace": "%s se conduira comme la %s.",
    "sum.clone": "Une nouvelle voiture « %s » est créée. Elle ressemble à la %s et se conduit comme la %s.",
    "sum.parts_all": "Toute la conduite est copiée.",
    "sum.parts": "Seulement ceci est copié : %s.",
    "sum.nothing": "Rien n'est coché - cochez quelque chose à l'étape 3.",
    "sum.keeps": "Elle garde sa position de carrosserie, sa voie, sa vue cockpit et ses phares.",
    "sum.keeps_some": "Certains réglages d'apparence viennent de la %s (voir Plus d'options).",
    "sum.backup": "Une sauvegarde est faite d'abord.",
    "sum.original": "L'originale (%s) n'est pas touchée.",
    "sum.need_name": "Tapez un nom pour la nouvelle voiture.",
    "go": "Échanger  ➜",
    "working": "En cours…",
    "pick.title": "Choisir une voiture",
    "pick.type": "Tapez pour chercher :",
    "pick.ok": "Choisir",
    "pick.cancel": "Annuler",
    "pick.count": "%d voitures",
    "packed_tag": "   [compressée]",
    "lib.title.engines": "Moteurs",
    "lib.sub.engines": "Enregistrez le moteur de n'importe quelle voiture, puis mettez-le dans une autre.",
    "lib.title.tyres": "Pneus",
    "lib.sub.tyres": "Enregistrez les pneus de n'importe quelle voiture, puis montez-les sur une autre.",
    "lib.save.engines": "+  Enregistrer le moteur d'une voiture",
    "lib.save.tyres": "+  Enregistrer les pneus d'une voiture",
    "lib.saved.engines": "MOTEURS ENREGISTRÉS",
    "lib.saved.tyres": "PNEUS ENREGISTRÉS",
    "lib.empty.engines": "Aucun moteur enregistré.\n\nCliquez sur « Enregistrer le moteur d'une voiture ».",
    "lib.empty.tyres": "Aucun jeu de pneus enregistré.\n\nCliquez sur « Enregistrer les pneus d'une voiture ».",
    "lib.pick": "Choisissez un élément à gauche.",
    "lib.from": "Provenance :  %s",
    "lib.sound_yes": "♪  Avec le son du moteur",
    "lib.sound_no": "Sans son",
    "lib.saved_on": "Enregistré :  %s",
    "lib.put.engines": "Mettre ce moteur dans une voiture…",
    "lib.put.tyres": "Monter ces pneus sur une voiture…",
    "lib.use_sound": "Changer aussi le son du moteur",
    "lib.delete": "Supprimer",
    "lib.open": "Ouvrir le dossier de la bibliothèque",
    "lib.tyres_note": "Seule la physique des pneus est stockée - l'aspect 3D des roues reste celui de la voiture.",
    "dlg.save_title": "Enregistrer dans la bibliothèque",
    "dlg.name": "Nom :",
    "dlg.with_sound": "Inclure le son du moteur",
    "dlg.save": "Enregistrer",
    "bk.title": "Sauvegardes",
    "bk.sub": "Chaque modification crée d'abord une sauvegarde. Choisissez une voiture pour annuler.",
    "bk.cars": "VOITURES AVEC SAUVEGARDES",
    "bk.none": "Pas encore de sauvegarde.\n\nElles apparaissent après votre premier échange.",
    "bk.pick": "Choisissez une voiture à gauche.",
    "bk.list": "SAUVEGARDES DE %s",
    "bk.restore": "Restaurer cette sauvegarde",
    "bk.delete": "Supprimer la sauvegarde",
    "bk.confirm_restore": "Remettre « %s » comme avant la modification du %s ?",
    "bk.confirm_delete": "Supprimer la sauvegarde du %s ?\n\nC'est définitif.",
    "bk.what": "Avant : %s",
    "bk.unknown": "une modification",
    "bk.count": "%d sauvegardes",
    "bk.everything": "tout",
    "status.ready": "Prêt.",
    "details_show": "Détails ▴",
    "details_hide": "Détails ▾",
    "g.engine": "Moteur",
    "g.sound": "Son du moteur",
    "g.transmission": "Transmission et différentiel",
    "g.gearbox": "Boîte et embrayage",
    "g.suspension": "Suspension",
    "g.steering": "Direction",
    "g.mass": "Poids",
    "g.inertia": "Inertie",
    "g.tyres": "Pneus",
    "g.brakes": "Freins",
    "g.aero": "Aéro",
    "g.electronics": "Électronique (ABS/TC/ERS)",
    "g.fuel": "Carburant",
    "g.setup": "Limites de réglages",
    "g.ai": "Conduite IA",
    "g.damage": "Dégâts",
    "g.other": "Tout le reste",
    "m.same_car": "Choisissez deux voitures différentes.",
    "m.no_groups": "Rien n'est coché à copier.",
    "m.no_root": "Impossible de trouver content\\cars dans ce dossier. Choisissez votre dossier 'assettocorsa'.",
    "m.busy": "Patientez, la tâche précédente est encore en cours.",
    "m.confirm_swap": "%s doit se conduire comme la %s ?\n\nUne sauvegarde est faite d'abord, vous pourrez annuler.",
    "m.confirm_clone": "Créer une nouvelle voiture « %s » ?\n\nElle ressemble à la %s et se conduit comme la %s.",
    "m.ask_unpack": "« %s » est compressée (data.acd seulement).\n\nLa décompresser automatiquement ? Le data.acd d'origine n'est pas modifié.",
    "m.cancel_unpack": "Annulé : '%s' ne peut pas être utilisée sans décompression.",
    "m.done_swap": "Terminé ! Lancez le jeu et choisissez « %s ».",
    "m.failed": "Un problème est survenu :\n%s\n\nLa voiture n'a pas été modifiée.",
    "m.restored": "Restauré. La voiture est comme avant.",
    "m.lib_exists_engines": "Un moteur nommé « %s » existe déjà. Le remplacer ?",
    "m.lib_exists_tyres": "Un jeu de pneus nommé « %s » existe déjà. Le remplacer ?",
    "m.lib_saved": "« %s » enregistré.",
    "m.lib_applied": "Terminé ! « %s » est maintenant sur la %s.",
    "m.lib_confirm_apply": "Mettre « %s » sur la %s ?\n\nUne sauvegarde est faite d'abord.",
    "m.lib_confirm_delete": "Supprimer « %s » de la bibliothèque ?",
    "m.need_name": "Tapez d'abord un nom.",
    "m.choose_root": "Indiquez d'abord où se trouve Assetto Corsa : cliquez sur Modifier en bas à gauche.",
    "log.found": "%d voitures trouvées.",
    "log.head": "=== Échange de physique : %s  ->  %s ===",
    "log.groups": "Copie : %s",
    "log.unpacked": "data.acd de '%s' décompressé (%d fichiers).",
    "log.backup": "Sauvegarde de '%s' : %s",
    "log.acd": "data.acd renommé pour que le jeu lise le nouveau dossier data.",
    "log.clone": "Nouvelle voiture '%s' créée (dossier %s).",
    "log.rename": "Nom dans le jeu : '%s'.",
    "log.done": "TERMINÉ.",
    "log.restored": "'%s' restaurée depuis %s.",
    "log.sound": "Son du moteur de '%s' installé (banque renommée en %s.bank).",
    "log.sound_none": "  ! Aucun son trouvé pour '%s' (il faut sfx\\*.bank + GUIDs.txt) - son inchangé.",
    "log.sound_official": "  ! '%s' est une voiture officielle : son son est aussi listé dans content\\sfx\\GUIDs.txt, le nouveau son risque de ne pas être utilisé.",
    "log.lib_saved": "%s '%s' enregistré dans la bibliothèque (%d fichiers%s).",
    "log.lib_head": "=== Pose de %s '%s' sur %s ===",
    "log.with_sound": ", avec son",
    "set.title": "Paramètres",
    "set.sub": "Choisissez la langue et les couleurs de l'application.",
    "set.lang": "LANGUE",
    "set.theme": "THÈME DE COULEURS",
    "set.custom": "VOS PROPRES COULEURS",
    "set.custom_d": "Cliquez sur une couleur pour la changer. Le changement est immédiat.",
    "set.reset": "Revenir aux couleurs du thème",
    "set.pick_title": "Choisir une couleur",
    "col.accent": "Accent - boutons et surlignages",
    "col.bg": "Fond",
    "col.panel": "Panneaux et cartes",
    "col.fg": "Texte",
    "theme.ember": "Braise", "theme.ocean": "Océan", "theme.forest": "Forêt",
    "theme.violet": "Violet", "theme.gold": "Or de minuit", "theme.red": "Rouge course",
    "theme.light": "Clair", "theme.custom": "Personnalisé",
}

STR["es"] = {
    "lang_btn": "Idioma",
    "nav.swap": "Cambiar física",
    "nav.engines": "Motores",
    "nav.tyres": "Neumáticos",
    "nav.backups": "Copias de seguridad",
    "nav.settings": "Ajustes",
    "game_folder": "CARPETA DEL JUEGO",
    "change": "Cambiar",
    "folder_ok": "✓  %d coches encontrados",
    "folder_bad": "✗  No encontrada - pulsa Cambiar",
    "pick_root": "Elige tu carpeta assettocorsa",
    "swap.title": "Cambiar física",
    "swap.sub": "Haz que un coche se conduzca exactamente como otro, manteniendo su propio aspecto.",
    "card.donor": "1   COPIAR LA CONDUCCIÓN DE",
    "card.donor_hint": "el coche cuya conducción quieres",
    "card.body": "2   A ESTE COCHE",
    "card.body_hint": "el coche que recibe la nueva conducción",
    "choose_car": "Elegir un coche…",
    "change_car": "Cambiar",
    "badge.ready": "●  Listo",
    "badge.packed": "●  Empaquetado (data.acd) - se desempaqueta solo",
    "step3": "3   QUÉ COPIAR",
    "preset.all": "Todo",
    "preset.all_d": "Toda la conducción.\nRecomendado.",
    "preset.engine": "Motor y caja",
    "preset.engine_d": "Potencia, sonido,\nmarchas y tracción.",
    "preset.handling": "Manejo",
    "preset.handling_d": "Suspensión, neumáticos,\ndirección, frenos, aero y peso.",
    "preset.custom": "Elegir yo",
    "preset.custom_d": "Marca exactamente\nlo que quieres.",
    "step4": "4   QUÉ HACER",
    "res.inplace": "Cambiar %s",
    "res.inplace_d": "Primero se hace una copia.\nSe puede deshacer en Copias de seguridad.",
    "res.clone": "Crear un coche nuevo",
    "res.clone_d": "%s se queda tal como está.\nEl coche nuevo aparece en tu lista.",
    "car2": "coche 2",
    "car1": "coche 1",
    "clone_name_lbl": "Nombre del coche nuevo:",
    "new_name_lbl": "Nuevo nombre en el juego (opcional):",
    "more_show": "▸  Más opciones",
    "more_hide": "▾  Más opciones",
    "keep.geometry": "Mantener la posición de carrocería y ruedas (%s)",
    "keep.track": "Mantener el ancho de vía (%s) - las ruedas no sobresalen",
    "keep.camera": "Mantener la vista de cabina y la posición del piloto (%s)",
    "keep.visual": "Mantener luces, salpicadero y retrovisores (%s)",
    "tip.geometry": "car.ini: GRAPHICS_OFFSET, GRAPHICS_PITCH_ROTATION\nsuspensions.ini: WHEELBASE, CG_LOCATION, [GRAPHICS_OFFSETS],\n[FRONT]/[REAR] BASEY + BASE_R_OFFSET",
    "tip.track": "suspensions.ini: [FRONT]/[REAR] TRACK y RIM_OFFSET",
    "tip.camera": "car.ini [GRAPHICS] y driver3d.ini",
    "tip.visual": "luces, instrumentos, retrovisores, colliders, LOD, limpiaparabrisas...",
    "sum.need_both": "Elige los dos coches para continuar.",
    "sum.inplace": "%s se conducirá como el %s.",
    "sum.clone": "Se crea un coche nuevo «%s». Se ve como el %s y se conduce como el %s.",
    "sum.parts_all": "Se copia toda la conducción.",
    "sum.parts": "Solo se copia: %s.",
    "sum.nothing": "No hay nada marcado - marca algo en el paso 3.",
    "sum.keeps": "Mantiene su posición de carrocería, ancho de vía, vista de cabina y luces.",
    "sum.keeps_some": "Algunos ajustes visuales vienen del %s (ver Más opciones).",
    "sum.backup": "Primero se hace una copia.",
    "sum.original": "El original (%s) no se toca.",
    "sum.need_name": "Escribe un nombre para el coche nuevo.",
    "go": "Cambiar física  ➜",
    "working": "Trabajando…",
    "pick.title": "Elegir un coche",
    "pick.type": "Escribe para buscar:",
    "pick.ok": "Elegir",
    "pick.cancel": "Cancelar",
    "pick.count": "%d coches",
    "packed_tag": "   [empaquetado]",
    "lib.title.engines": "Motores",
    "lib.sub.engines": "Guarda el motor de cualquier coche y ponlo en cualquier otro.",
    "lib.title.tyres": "Neumáticos",
    "lib.sub.tyres": "Guarda los neumáticos de cualquier coche y ponlos en cualquier otro.",
    "lib.save.engines": "+  Guardar el motor de un coche",
    "lib.save.tyres": "+  Guardar los neumáticos de un coche",
    "lib.saved.engines": "MOTORES GUARDADOS",
    "lib.saved.tyres": "NEUMÁTICOS GUARDADOS",
    "lib.empty.engines": "Todavía no hay motores guardados.\n\nPulsa «Guardar el motor de un coche».",
    "lib.empty.tyres": "Todavía no hay neumáticos guardados.\n\nPulsa «Guardar los neumáticos de un coche».",
    "lib.pick": "Elige uno a la izquierda.",
    "lib.from": "Origen:  %s",
    "lib.sound_yes": "♪  Incluye el sonido del motor",
    "lib.sound_no": "Sin sonido",
    "lib.saved_on": "Guardado:  %s",
    "lib.put.engines": "Poner este motor en un coche…",
    "lib.put.tyres": "Poner estos neumáticos en un coche…",
    "lib.use_sound": "Cambiar también el sonido del motor",
    "lib.delete": "Borrar",
    "lib.open": "Abrir la carpeta de la biblioteca",
    "lib.tyres_note": "Solo se guarda la física de los neumáticos - el aspecto 3D de las ruedas sigue siendo el del coche.",
    "dlg.save_title": "Guardar en la biblioteca",
    "dlg.name": "Nombre:",
    "dlg.with_sound": "Incluir el sonido del motor",
    "dlg.save": "Guardar",
    "bk.title": "Copias de seguridad",
    "bk.sub": "Cada cambio hace antes una copia. Elige un coche para deshacer un cambio.",
    "bk.cars": "COCHES CON COPIAS",
    "bk.none": "Todavía no hay copias.\n\nAparecen después de tu primer cambio.",
    "bk.pick": "Elige un coche a la izquierda.",
    "bk.list": "COPIAS DE %s",
    "bk.restore": "Restaurar esta copia",
    "bk.delete": "Borrar copia",
    "bk.confirm_restore": "¿Dejar «%s» como estaba antes del cambio del %s?",
    "bk.confirm_delete": "¿Borrar la copia del %s?\n\nNo se puede deshacer.",
    "bk.what": "Antes de: %s",
    "bk.unknown": "un cambio",
    "bk.count": "%d copias",
    "bk.everything": "todo",
    "status.ready": "Listo.",
    "details_show": "Detalles ▴",
    "details_hide": "Detalles ▾",
    "g.engine": "Motor",
    "g.sound": "Sonido del motor",
    "g.transmission": "Tracción y diferencial",
    "g.gearbox": "Caja y embrague",
    "g.suspension": "Suspensión",
    "g.steering": "Dirección",
    "g.mass": "Peso",
    "g.inertia": "Inercia",
    "g.tyres": "Neumáticos",
    "g.brakes": "Frenos",
    "g.aero": "Aero",
    "g.electronics": "Electrónica (ABS/TC/ERS)",
    "g.fuel": "Combustible",
    "g.setup": "Límites de reglaje",
    "g.ai": "Conducción IA",
    "g.damage": "Daños",
    "g.other": "Todo lo demás",
    "m.same_car": "Elige dos coches distintos.",
    "m.no_groups": "No hay nada marcado para copiar.",
    "m.no_root": "No se encuentra content\\cars en esa carpeta. Elige tu carpeta 'assettocorsa'.",
    "m.busy": "Espera, el trabajo anterior sigue en marcha.",
    "m.confirm_swap": "¿Hacer que %s se conduzca como el %s?\n\nPrimero se hace una copia, así que puedes deshacerlo.",
    "m.confirm_clone": "¿Crear un coche nuevo «%s»?\n\nSe ve como el %s y se conduce como el %s.",
    "m.ask_unpack": "«%s» está empaquetado (solo data.acd).\n\n¿Desempaquetarlo automáticamente? El data.acd original no se cambia.",
    "m.cancel_unpack": "Cancelado: '%s' no se puede usar sin desempaquetar.",
    "m.done_swap": "¡Hecho! Abre el juego y elige «%s».",
    "m.failed": "Algo salió mal:\n%s\n\nEl coche se quedó como estaba.",
    "m.restored": "Restaurado. El coche está como antes.",
    "m.lib_exists_engines": "Ya hay un motor llamado «%s». ¿Reemplazarlo?",
    "m.lib_exists_tyres": "Ya hay neumáticos llamados «%s». ¿Reemplazarlos?",
    "m.lib_saved": "«%s» guardado.",
    "m.lib_applied": "¡Hecho! «%s» ya está en el %s.",
    "m.lib_confirm_apply": "¿Poner «%s» en el %s?\n\nPrimero se hace una copia.",
    "m.lib_confirm_delete": "¿Borrar «%s» de la biblioteca?",
    "m.need_name": "Primero escribe un nombre.",
    "m.choose_root": "Primero indica dónde está Assetto Corsa: pulsa Cambiar abajo a la izquierda.",
    "log.found": "%d coches encontrados.",
    "log.head": "=== Cambio de física: %s  ->  %s ===",
    "log.groups": "Copiando: %s",
    "log.unpacked": "data.acd de '%s' desempaquetado (%d archivos).",
    "log.backup": "Copia de '%s': %s",
    "log.acd": "data.acd renombrado para que el juego lea la nueva carpeta data.",
    "log.clone": "Coche nuevo '%s' creado (carpeta %s).",
    "log.rename": "Nombre en el juego: '%s'.",
    "log.done": "HECHO.",
    "log.restored": "'%s' restaurado desde %s.",
    "log.sound": "Sonido del motor de '%s' instalado (banco renombrado a %s.bank).",
    "log.sound_none": "  ! No se encontró sonido para '%s' (hace falta sfx\\*.bank + GUIDs.txt) - sonido sin cambios.",
    "log.sound_official": "  ! '%s' es un coche oficial: su sonido también está en content\\sfx\\GUIDs.txt, puede que no se use el sonido nuevo.",
    "log.lib_saved": "%s '%s' guardado en la biblioteca (%d archivos%s).",
    "log.lib_head": "=== Poniendo %s '%s' en %s ===",
    "log.with_sound": ", con sonido",
    "set.title": "Ajustes",
    "set.sub": "Elige el idioma y los colores de la aplicación.",
    "set.lang": "IDIOMA",
    "set.theme": "TEMA DE COLORES",
    "set.custom": "TUS PROPIOS COLORES",
    "set.custom_d": "Pulsa un color para cambiarlo. El cambio se ve al momento.",
    "set.reset": "Volver a los colores del tema",
    "set.pick_title": "Elige un color",
    "col.accent": "Acento - botones y resaltes",
    "col.bg": "Fondo",
    "col.panel": "Paneles y tarjetas",
    "col.fg": "Texto",
    "theme.ember": "Brasa", "theme.ocean": "Océano", "theme.forest": "Bosque",
    "theme.violet": "Violeta", "theme.gold": "Oro de medianoche", "theme.red": "Rojo carreras",
    "theme.light": "Claro", "theme.custom": "Personalizado",
}

# =============================================================================
# Colour themes (4 base colours, the rest is worked out from them)
# =============================================================================
THEMES = {
    "ember":  {"accent": "#ff5a36", "bg": "#121419", "panel": "#1b1e25", "fg": "#eceef2"},
    "ocean":  {"accent": "#2bb3ff", "bg": "#0e141c", "panel": "#16202b", "fg": "#e8f1f8"},
    "forest": {"accent": "#3fcf7a", "bg": "#101512", "panel": "#18201b", "fg": "#e9f2ec"},
    "violet": {"accent": "#a77bff", "bg": "#13111b", "panel": "#1d1a28", "fg": "#efecf6"},
    "gold":   {"accent": "#f2b13a", "bg": "#0f1116", "panel": "#191c23", "fg": "#f1eee6"},
    "red":    {"accent": "#e3242b", "bg": "#121212", "panel": "#1d1d1f", "fg": "#f2f2f2"},
    "light":  {"accent": "#e8492a", "bg": "#eef0f4", "panel": "#ffffff", "fg": "#1c1f26"},
}


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _mix(a, b, t):
    ra, rb = _hex(a), _hex(b)
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(ra, rb))


def _lum(c):
    r, g, b = _hex(c)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255


def build_palette(base):
    bg, panel, fg, acc = base["bg"], base["panel"], base["fg"], base["accent"]
    light = _lum(bg) > 0.5
    return {
        "bg": bg, "panel": panel, "fg": fg, "accent": acc,
        "side": _mix(bg, fg, 0.06) if light else _mix(bg, "#000000", 0.35),
        "panel2": _mix(panel, fg, 0.06),
        "line": _mix(panel, fg, 0.16),
        "sel": _mix(panel, fg, 0.10),
        "muted": _mix(fg, bg, 0.45),
        "accent_dk": _mix(acc, "#000000", 0.18),
        "on_accent": "#111111" if _lum(acc) > 0.62 else "#ffffff",
        "good": "#1e9e55" if light else "#5fd08a",
        "warn": "#b7791f" if light else "#f3b54a",
    }

STR["en"].update({
    "log.stats": "Content Manager stats updated: %s.",
    "log.setups_none": "  No saved setups found for '%s'.",
    "log.setups": "Copied %d saved setups from '%s'.",
    "log.tuned": "Tuned: %s.",
    "log.packed": "Packed '%s' into data.acd (%d files). The game now reads data.acd.",
    "log.cleanup": "Cleaned up %d backups, freed %s.",
    "m.tune_nothing": "Nothing to change - move a slider first.",
    "m.pack_nodata": "This car has no data folder to pack (it is already packed).",
    "m.no_original": "This car has no backups, so it is already original.",
    "keep.tyresize": "Keep %s's tyre size (wheels don't float or sink)",
    "tip.tyresize": "tyres.ini: RADIUS and RIM_RADIUS of every compound",
    "opt.stats": "Update the stats Content Manager shows (power, weight…)",
    "tip.stats": "ui_car.json: specs, power and torque graphs",
    "opt.setups": "Copy the saved setups of the %s",
    "tip.setups": "Documents\\Assetto Corsa\\setups",
    "preview_btn": "Preview changes",
    "pv.title": "What changes",
    "pv.col_now": "%s now",
    "pv.col_after": "After the swap",
    "pv.col_donor": "%s",
    "pv.note_power": "Power and torque are worked out from the engine files, so they can differ a little from the game.",
    "pv.tyre_kept": "Tyre size kept: the %s's tyres are %.0f mm %s, so the wheels would have floated or sunk.",
    "pv.tyre_diff": "Careful: the %s's tyres are %.0f mm %s. The wheels may float or sink into the road - tick “Keep tyre size” in More options to fix it.",
    "pv.track_diff": "Careful: the track gets %.0f mm wider - the wheels may stick out of the body.",
    "pv.bigger": "bigger",
    "pv.smaller": "smaller",
    "pv.batch": "Showing the first of %d cars.",
    "pv.swap_now": "Swap now",
    "pv.close": "Close",
    "pv.loading": "Working out the changes…",
    "st.power": "Power", "st.torque": "Torque", "st.weight": "Weight", "st.drive": "Drive",
    "st.gears": "Gears", "st.limiter": "Rev limit", "st.tyre": "Tyres", "st.tyre_radius": "Tyre radius",
    "st.wheelbase": "Wheelbase", "st.track": "Front track", "st.steer_lock": "Steering lock",
    "st.fuel": "Fuel tank",
    "multi_pick": "or pick several cars…",
    "pick.multi_title": "Choose several cars",
    "pick.multi_ok": "Choose %d cars",
    "pick.multi_hint": "Click cars to tick them, click again to untick.",
    "pick.brand": "Brand:",
    "pick.tag": "Type:",
    "pick.all": "All",
    "pick.no_img": "No picture",
    "pick.pil": "Install Pillow to see car pictures.",
    "cars_n": "%d cars",
    "cars_more": "and %d more",
    "sum.batch": "%d cars will drive like the %s.",
    "sum.batch_clone": "%d new cars are made, each one driving like the %s.",
    "res.inplace_n": "Change these %d cars",
    "res.clone_n": "Make %d new cars",
    "res.clone_auto": "Each new car is named “<car> (%s)”.",
    "m.confirm_batch": "Make %d cars drive like the %s?\n\nEach car is backed up first.",
    "m.confirm_batch_clone": "Make %d new cars that drive like the %s?\n\nThe originals are not touched.",
    "m.done_batch": "Done! %d of %d cars finished.",
    "m.batch_errors": "These cars had a problem:\n\n%s",
    "open_folder": "Open folder",
    "nav.tune": "Tune & tools",
    "tune.title": "Tune & tools",
    "tune.sub": "Fine-tune a car without opening any files, or pack it back up.",
    "tune.car": "CAR",
    "tune.pick": "Choose the car to tune…",
    "tune.loading": "Reading the car…",
    "tune.sliders": "QUICK TUNING",
    "tune.power": "Power",
    "tune.weight": "Weight",
    "tune.grip": "Tyre grip",
    "tune.brakes": "Brake power",
    "tune.steer": "Steering lock",
    "tune.apply": "Apply tuning",
    "tune.reset": "Reset sliders",
    "tune.na": "not available for this car",
    "tune.note": "A backup is made first - undo it on the Backups page.",
    "tune.done": "Done! %s is tuned.",
    "tune.confirm": "Apply these changes to %s?\n\n%s",
    "tune.tools": "TOOLS",
    "tune.pack": "Pack into data.acd",
    "tune.pack_d": "Locks the car's files back into data.acd - for sharing, or for a server that checks car files.",
    "tune.pack_confirm": "Pack %s into data.acd?",
    "tune.packed": "Done! %s is packed.",
    "tune.open_d": "Open the car's folder in Explorer.",
    "bk.used": "All backups use %s",
    "bk.cleanup": "Clean up…",
    "bk.original": "Back to original",
    "bk.original_d": "Undo every change ever made to this car.",
    "bk.confirm_original": "Put “%s” back to how it was before you ever changed it?",
    "cl.title": "Clean up backups",
    "cl.keep": "Keep this many of the newest backups for each car:",
    "cl.keep_orig": "Always keep the original (oldest) backup",
    "cl.go": "Clean up",
    "cl.done": "Removed %d backups and freed %s.",
    "set.setups": "SETUPS FOLDER",
    "set.setups_none": "Not found - click Change and pick Documents\\Assetto Corsa\\setups",
})

STR["fr"].update({
    "log.stats": "Stats de Content Manager mises à jour : %s.",
    "log.setups_none": "  Aucun réglage enregistré trouvé pour '%s'.",
    "log.setups": "%d réglages enregistrés copiés depuis '%s'.",
    "log.tuned": "Réglé : %s.",
    "log.packed": "'%s' compressée dans data.acd (%d fichiers). Le jeu lit maintenant data.acd.",
    "log.cleanup": "%d sauvegardes supprimées, %s libérés.",
    "m.tune_nothing": "Rien à changer - déplacez d'abord un curseur.",
    "m.pack_nodata": "Cette voiture n'a pas de dossier data à compresser (elle est déjà compressée).",
    "m.no_original": "Cette voiture n'a pas de sauvegarde, elle est donc d'origine.",
    "keep.tyresize": "Garder la taille des pneus (%s) - les roues ne flottent ni ne s'enfoncent",
    "tip.tyresize": "tyres.ini : RADIUS et RIM_RADIUS de chaque gomme",
    "opt.stats": "Mettre à jour les stats affichées par Content Manager (puissance, poids…)",
    "tip.stats": "ui_car.json : specs, courbes de puissance et de couple",
    "opt.setups": "Copier les réglages enregistrés de la %s",
    "tip.setups": "Documents\\Assetto Corsa\\setups",
    "preview_btn": "Aperçu des changements",
    "pv.title": "Ce qui change",
    "pv.col_now": "%s maintenant",
    "pv.col_after": "Après l'échange",
    "pv.col_donor": "%s",
    "pv.note_power": "La puissance et le couple sont calculés à partir des fichiers moteur et peuvent un peu différer du jeu.",
    "pv.tyre_kept": "Taille des pneus gardée : les pneus de la %s sont %.0f mm plus %s, les roues auraient flotté ou se seraient enfoncées.",
    "pv.tyre_diff": "Attention : les pneus de la %s sont %.0f mm plus %s. Les roues risquent de flotter ou de s'enfoncer - cochez « Garder la taille des pneus » dans Plus d'options.",
    "pv.track_diff": "Attention : la voie s'élargit de %.0f mm - les roues risquent de dépasser de la carrosserie.",
    "pv.bigger": "grands",
    "pv.smaller": "petits",
    "pv.batch": "Affichage de la première des %d voitures.",
    "pv.swap_now": "Échanger maintenant",
    "pv.close": "Fermer",
    "pv.loading": "Calcul des changements…",
    "st.power": "Puissance", "st.torque": "Couple", "st.weight": "Poids", "st.drive": "Transmission",
    "st.gears": "Rapports", "st.limiter": "Limiteur", "st.tyre": "Pneus", "st.tyre_radius": "Rayon des pneus",
    "st.wheelbase": "Empattement", "st.track": "Voie avant", "st.steer_lock": "Braquage",
    "st.fuel": "Réservoir",
    "multi_pick": "ou choisir plusieurs voitures…",
    "pick.multi_title": "Choisir plusieurs voitures",
    "pick.multi_ok": "Choisir %d voitures",
    "pick.multi_hint": "Cliquez pour cocher une voiture, cliquez encore pour la décocher.",
    "pick.brand": "Marque :",
    "pick.tag": "Type :",
    "pick.all": "Toutes",
    "pick.no_img": "Pas d'image",
    "pick.pil": "Installez Pillow pour voir les images des voitures.",
    "cars_n": "%d voitures",
    "cars_more": "et %d autres",
    "sum.batch": "%d voitures se conduiront comme la %s.",
    "sum.batch_clone": "%d nouvelles voitures sont créées, chacune se conduit comme la %s.",
    "res.inplace_n": "Modifier ces %d voitures",
    "res.clone_n": "Créer %d nouvelles voitures",
    "res.clone_auto": "Chaque nouvelle voiture s'appelle « <voiture> (%s) ».",
    "m.confirm_batch": "%d voitures doivent se conduire comme la %s ?\n\nChaque voiture est d'abord sauvegardée.",
    "m.confirm_batch_clone": "Créer %d nouvelles voitures qui se conduisent comme la %s ?\n\nLes originales ne sont pas touchées.",
    "m.done_batch": "Terminé ! %d sur %d voitures faites.",
    "m.batch_errors": "Ces voitures ont eu un problème :\n\n%s",
    "open_folder": "Ouvrir le dossier",
    "nav.tune": "Réglages et outils",
    "tune.title": "Réglages et outils",
    "tune.sub": "Ajustez une voiture sans ouvrir de fichier, ou recompressez-la.",
    "tune.car": "VOITURE",
    "tune.pick": "Choisir la voiture à régler…",
    "tune.loading": "Lecture de la voiture…",
    "tune.sliders": "RÉGLAGE RAPIDE",
    "tune.power": "Puissance",
    "tune.weight": "Poids",
    "tune.grip": "Adhérence des pneus",
    "tune.brakes": "Force de freinage",
    "tune.steer": "Braquage",
    "tune.apply": "Appliquer les réglages",
    "tune.reset": "Remettre les curseurs",
    "tune.na": "non disponible pour cette voiture",
    "tune.note": "Une sauvegarde est faite d'abord - annulable dans Sauvegardes.",
    "tune.done": "Terminé ! %s est réglée.",
    "tune.confirm": "Appliquer ces changements à %s ?\n\n%s",
    "tune.tools": "OUTILS",
    "tune.pack": "Compresser en data.acd",
    "tune.pack_d": "Remet les fichiers de la voiture dans data.acd - pour la partager ou pour un serveur qui vérifie les fichiers.",
    "tune.pack_confirm": "Compresser %s en data.acd ?",
    "tune.packed": "Terminé ! %s est compressée.",
    "tune.open_d": "Ouvrir le dossier de la voiture dans l'Explorateur.",
    "bk.used": "Toutes les sauvegardes occupent %s",
    "bk.cleanup": "Nettoyer…",
    "bk.original": "Revenir à l'origine",
    "bk.original_d": "Annule tous les changements jamais faits sur cette voiture.",
    "bk.confirm_original": "Remettre « %s » comme avant toute modification ?",
    "cl.title": "Nettoyer les sauvegardes",
    "cl.keep": "Nombre de sauvegardes récentes à garder par voiture :",
    "cl.keep_orig": "Toujours garder la sauvegarde d'origine (la plus ancienne)",
    "cl.go": "Nettoyer",
    "cl.done": "%d sauvegardes supprimées, %s libérés.",
    "set.setups": "DOSSIER DES RÉGLAGES",
    "set.setups_none": "Introuvable - cliquez sur Modifier et choisissez Documents\\Assetto Corsa\\setups",
})

STR["es"].update({
    "log.stats": "Datos de Content Manager actualizados: %s.",
    "log.setups_none": "  No hay reglajes guardados para '%s'.",
    "log.setups": "%d reglajes guardados copiados de '%s'.",
    "log.tuned": "Ajustado: %s.",
    "log.packed": "'%s' empaquetado en data.acd (%d archivos). El juego ahora lee data.acd.",
    "log.cleanup": "%d copias borradas, %s liberados.",
    "m.tune_nothing": "Nada que cambiar - mueve antes un control.",
    "m.pack_nodata": "Este coche no tiene carpeta data para empaquetar (ya está empaquetado).",
    "m.no_original": "Este coche no tiene copias, así que ya es el original.",
    "keep.tyresize": "Mantener el tamaño de neumático (%s) - las ruedas no flotan ni se hunden",
    "tip.tyresize": "tyres.ini: RADIUS y RIM_RADIUS de cada compuesto",
    "opt.stats": "Actualizar los datos que muestra Content Manager (potencia, peso…)",
    "tip.stats": "ui_car.json: specs, curvas de potencia y par",
    "opt.setups": "Copiar los reglajes guardados del %s",
    "tip.setups": "Documents\\Assetto Corsa\\setups",
    "preview_btn": "Ver cambios",
    "pv.title": "Qué cambia",
    "pv.col_now": "%s ahora",
    "pv.col_after": "Después del cambio",
    "pv.col_donor": "%s",
    "pv.note_power": "La potencia y el par se calculan con los archivos del motor y pueden variar un poco respecto al juego.",
    "pv.tyre_kept": "Tamaño de neumático mantenido: los neumáticos del %s son %.0f mm más %s, las ruedas habrían flotado o se habrían hundido.",
    "pv.tyre_diff": "Cuidado: los neumáticos del %s son %.0f mm más %s. Las ruedas pueden flotar o hundirse - marca «Mantener el tamaño de neumático» en Más opciones.",
    "pv.track_diff": "Cuidado: la vía es %.0f mm más ancha - las ruedas pueden sobresalir de la carrocería.",
    "pv.bigger": "grandes",
    "pv.smaller": "pequeños",
    "pv.batch": "Se muestra el primero de %d coches.",
    "pv.swap_now": "Cambiar ahora",
    "pv.close": "Cerrar",
    "pv.loading": "Calculando los cambios…",
    "st.power": "Potencia", "st.torque": "Par", "st.weight": "Peso", "st.drive": "Tracción",
    "st.gears": "Marchas", "st.limiter": "Limitador", "st.tyre": "Neumáticos", "st.tyre_radius": "Radio del neumático",
    "st.wheelbase": "Batalla", "st.track": "Vía delantera", "st.steer_lock": "Giro del volante",
    "st.fuel": "Depósito",
    "multi_pick": "o elegir varios coches…",
    "pick.multi_title": "Elegir varios coches",
    "pick.multi_ok": "Elegir %d coches",
    "pick.multi_hint": "Pulsa un coche para marcarlo, pulsa otra vez para desmarcarlo.",
    "pick.brand": "Marca:",
    "pick.tag": "Tipo:",
    "pick.all": "Todos",
    "pick.no_img": "Sin imagen",
    "pick.pil": "Instala Pillow para ver las imágenes de los coches.",
    "cars_n": "%d coches",
    "cars_more": "y %d más",
    "sum.batch": "%d coches se conducirán como el %s.",
    "sum.batch_clone": "Se crean %d coches nuevos, cada uno se conduce como el %s.",
    "res.inplace_n": "Cambiar estos %d coches",
    "res.clone_n": "Crear %d coches nuevos",
    "res.clone_auto": "Cada coche nuevo se llama «<coche> (%s)».",
    "m.confirm_batch": "¿Hacer que %d coches se conduzcan como el %s?\n\nPrimero se hace una copia de cada uno.",
    "m.confirm_batch_clone": "¿Crear %d coches nuevos que se conduzcan como el %s?\n\nLos originales no se tocan.",
    "m.done_batch": "¡Hecho! %d de %d coches terminados.",
    "m.batch_errors": "Estos coches tuvieron un problema:\n\n%s",
    "open_folder": "Abrir carpeta",
    "nav.tune": "Ajustes y herramientas",
    "tune.title": "Ajustes y herramientas",
    "tune.sub": "Ajusta un coche sin abrir archivos, o vuelve a empaquetarlo.",
    "tune.car": "COCHE",
    "tune.pick": "Elegir el coche a ajustar…",
    "tune.loading": "Leyendo el coche…",
    "tune.sliders": "AJUSTE RÁPIDO",
    "tune.power": "Potencia",
    "tune.weight": "Peso",
    "tune.grip": "Agarre de neumáticos",
    "tune.brakes": "Fuerza de frenado",
    "tune.steer": "Giro del volante",
    "tune.apply": "Aplicar ajustes",
    "tune.reset": "Restablecer controles",
    "tune.na": "no disponible para este coche",
    "tune.note": "Primero se hace una copia - se puede deshacer en Copias de seguridad.",
    "tune.done": "¡Hecho! %s está ajustado.",
    "tune.confirm": "¿Aplicar estos cambios a %s?\n\n%s",
    "tune.tools": "HERRAMIENTAS",
    "tune.pack": "Empaquetar en data.acd",
    "tune.pack_d": "Vuelve a meter los archivos del coche en data.acd - para compartirlo o para un servidor que comprueba los archivos.",
    "tune.pack_confirm": "¿Empaquetar %s en data.acd?",
    "tune.packed": "¡Hecho! %s está empaquetado.",
    "tune.open_d": "Abrir la carpeta del coche en el Explorador.",
    "bk.used": "Todas las copias ocupan %s",
    "bk.cleanup": "Limpiar…",
    "bk.original": "Volver al original",
    "bk.original_d": "Deshace todos los cambios hechos a este coche.",
    "bk.confirm_original": "¿Dejar «%s» como estaba antes de cualquier cambio?",
    "cl.title": "Limpiar copias",
    "cl.keep": "Cuántas copias recientes guardar de cada coche:",
    "cl.keep_orig": "Guardar siempre la copia original (la más antigua)",
    "cl.go": "Limpiar",
    "cl.done": "%d copias borradas, %s liberados.",
    "set.setups": "CARPETA DE REGLAJES",
    "set.setups_none": "No encontrada - pulsa Cambiar y elige Documents\\Assetto Corsa\\setups",
})

STR["ru"].update({
    "log.stats": "Характеристики в Content Manager обновлены: %s.",
    "log.setups_none": "  Сохранённых настроек для '%s' не найдено.",
    "log.setups": "Скопировано сохранённых настроек: %d (от '%s').",
    "log.tuned": "Настроено: %s.",
    "log.packed": "'%s' упакована в data.acd (файлов: %d). Теперь игра читает data.acd.",
    "log.cleanup": "Удалено копий: %d, освобождено %s.",
    "m.tune_nothing": "Нечего менять - сначала передвиньте ползунок.",
    "m.pack_nodata": "У этой машины нет папки data для упаковки (она уже упакована).",
    "m.no_original": "У этой машины нет копий, значит она уже оригинальная.",
    "keep.tyresize": "Сохранить размер шин (%s) - колёса не висят и не проваливаются",
    "tip.tyresize": "tyres.ini: RADIUS и RIM_RADIUS каждого состава",
    "opt.stats": "Обновить характеристики в Content Manager (мощность, масса…)",
    "tip.stats": "ui_car.json: specs, графики мощности и момента",
    "opt.setups": "Скопировать сохранённые настройки: %s",
    "tip.setups": "Documents\\Assetto Corsa\\setups",
    "preview_btn": "Посмотреть изменения",
    "pv.title": "Что изменится",
    "pv.col_now": "%s сейчас",
    "pv.col_after": "После замены",
    "pv.col_donor": "%s",
    "pv.note_power": "Мощность и момент рассчитаны по файлам двигателя и могут немного отличаться от игры.",
    "pv.tyre_kept": "Размер шин сохранён: шины %s на %.0f мм %s, колёса висели бы или проваливались.",
    "pv.tyre_diff": "Внимание: шины %s на %.0f мм %s. Колёса могут висеть или проваливаться - отметьте «Сохранить размер шин» в разделе «Дополнительно».",
    "pv.track_diff": "Внимание: колея станет шире на %.0f мм - колёса могут торчать из кузова.",
    "pv.bigger": "больше",
    "pv.smaller": "меньше",
    "pv.batch": "Показана первая из %d машин.",
    "pv.swap_now": "Заменить сейчас",
    "pv.close": "Закрыть",
    "pv.loading": "Считаем изменения…",
    "st.power": "Мощность", "st.torque": "Момент", "st.weight": "Масса", "st.drive": "Привод",
    "st.gears": "Передачи", "st.limiter": "Отсечка", "st.tyre": "Шины", "st.tyre_radius": "Радиус шины",
    "st.wheelbase": "Колёсная база", "st.track": "Передняя колея", "st.steer_lock": "Угол руля",
    "st.fuel": "Бак",
    "multi_pick": "или выбрать несколько машин…",
    "pick.multi_title": "Выбор нескольких машин",
    "pick.multi_ok": "Выбрать (%d)",
    "pick.multi_hint": "Нажмите на машину, чтобы отметить, ещё раз - чтобы снять.",
    "pick.brand": "Марка:",
    "pick.tag": "Тип:",
    "pick.all": "Все",
    "pick.no_img": "Нет картинки",
    "pick.pil": "Установите Pillow, чтобы видеть картинки машин.",
    "cars_n": "машин: %d",
    "cars_more": "и ещё %d",
    "sum.batch": "Машин: %d - будут ездить как %s.",
    "sum.batch_clone": "Новых машин будет создано: %d, каждая ездит как %s.",
    "res.inplace_n": "Изменить эти машины (%d)",
    "res.clone_n": "Создать новые машины (%d)",
    "res.clone_auto": "Каждая новая машина называется «<машина> (%s)».",
    "m.confirm_batch": "Машин: %d - будут ездить как %s?\n\nПеред этим каждой делается копия.",
    "m.confirm_batch_clone": "Создать новые машины (%d), которые ездят как %s?\n\nОригиналы не меняются.",
    "m.done_batch": "Готово! Сделано %d из %d.",
    "m.batch_errors": "С этими машинами возникла проблема:\n\n%s",
    "open_folder": "Открыть папку",
    "nav.tune": "Тюнинг и инструменты",
    "tune.title": "Тюнинг и инструменты",
    "tune.sub": "Подстройте машину без открытия файлов или упакуйте её обратно.",
    "tune.car": "МАШИНА",
    "tune.pick": "Выбрать машину для настройки…",
    "tune.loading": "Читаем машину…",
    "tune.sliders": "БЫСТРАЯ НАСТРОЙКА",
    "tune.power": "Мощность",
    "tune.weight": "Масса",
    "tune.grip": "Сцепление шин",
    "tune.brakes": "Сила тормозов",
    "tune.steer": "Угол руля",
    "tune.apply": "Применить",
    "tune.reset": "Сбросить ползунки",
    "tune.na": "недоступно для этой машины",
    "tune.note": "Сначала делается копия - отменить можно в «Резервных копиях».",
    "tune.done": "Готово! %s настроена.",
    "tune.confirm": "Применить эти изменения к %s?\n\n%s",
    "tune.tools": "ИНСТРУМЕНТЫ",
    "tune.pack": "Упаковать в data.acd",
    "tune.pack_d": "Запаковывает файлы машины обратно в data.acd - чтобы поделиться или для сервера с проверкой файлов.",
    "tune.pack_confirm": "Упаковать %s в data.acd?",
    "tune.packed": "Готово! %s упакована.",
    "tune.open_d": "Открыть папку машины в Проводнике.",
    "bk.used": "Все копии занимают %s",
    "bk.cleanup": "Очистить…",
    "bk.original": "Вернуть оригинал",
    "bk.original_d": "Отменить все изменения, когда-либо сделанные с этой машиной.",
    "bk.confirm_original": "Вернуть «%s» к состоянию до самого первого изменения?",
    "cl.title": "Очистка копий",
    "cl.keep": "Сколько последних копий оставить для каждой машины:",
    "cl.keep_orig": "Всегда оставлять оригинальную (самую старую) копию",
    "cl.go": "Очистить",
    "cl.done": "Удалено копий: %d, освобождено %s.",
    "set.setups": "ПАПКА НАСТРОЕК",
    "set.setups_none": "Не найдена - нажмите «Изменить» и выберите Documents\\Assetto Corsa\\setups",
})

LANG_NAMES[:] = [("en", "English"), ("fr", "Français"), ("es", "Español"), ("it", "Italiano"),
                 ("pt", "Português"), ("ru", "Русский")]

STR["it"] = {
    'lang_btn': 'Lingua',
    'nav.swap': 'Scambio fisica',
    'nav.engines': 'Motori',
    'nav.tyres': 'Gomme',
    'nav.backups': 'Backup',
    'game_folder': 'CARTELLA DEL GIOCO',
    'change': 'Cambia',
    'folder_ok': '✓  %d auto trovate',
    'folder_bad': '✗  Non trovata - clicca Cambia',
    'pick_root': 'Scegli la tua cartella assettocorsa',
    'swap.title': 'Scambio fisica',
    'swap.sub': "Fai guidare un'auto esattamente come un'altra, mantenendo il suo aspetto.",
    'card.donor': '1   COPIA LA GUIDA DI',
    'card.donor_hint': "l'auto di cui vuoi la guida",
    'card.body': '2   SU QUESTA AUTO',
    'card.body_hint': "l'auto che riceve la nuova guida",
    'choose_car': "Scegli un'auto…",
    'change_car': 'Cambia',
    'badge.ready': '●  Pronta',
    'badge.packed': '●  Compressa (data.acd) - estratta automaticamente',
    'step3': '3   COSA COPIARE',
    'preset.all': 'Tutto',
    'preset.all_d': 'Tutto il comportamento.\nConsigliato.',
    'preset.engine': 'Motore e cambio',
    'preset.engine_d': 'Potenza, suono,\nmarce e trazione.',
    'preset.handling': 'Guidabilità',
    'preset.handling_d': 'Sospensioni, gomme, sterzo,\nfreni, aero e peso.',
    'preset.custom': 'Scelgo io',
    'preset.custom_d': 'Spunta esattamente\nciò che vuoi.',
    'step4': '4   COSA FARE',
    'res.inplace': 'Modifica %s',
    'res.inplace_d': 'Prima viene fatto un backup.\nAnnulla quando vuoi nella pagina Backup.',
    'res.clone': "Crea un'auto nuova",
    'res.clone_d': "%s resta esattamente com'è.\nL'auto nuova compare nella tua lista.",
    'car2': 'auto 2',
    'car1': 'auto 1',
    'clone_name_lbl': "Nome dell'auto nuova:",
    'new_name_lbl': 'Nuovo nome nel gioco (facoltativo):',
    'more_show': '▸  Altre opzioni',
    'more_hide': '▾  Altre opzioni',
    'keep.geometry': 'Mantieni la posizione di carrozzeria e ruote (%s)',
    'keep.track': 'Mantieni la carreggiata (%s) - le ruote restano dentro la carrozzeria',
    'keep.camera': 'Mantieni la vista abitacolo e la posizione del pilota (%s)',
    'keep.visual': 'Mantieni luci, cruscotto e specchietti (%s)',
    'tip.geometry': 'car.ini: GRAPHICS_OFFSET, GRAPHICS_PITCH_ROTATION\nsuspensions.ini: WHEELBASE, CG_LOCATION, [GRAPHICS_OFFSETS],\n[FRONT]/[REAR] BASEY + BASE_R_OFFSET',
    'tip.track': 'suspensions.ini: [FRONT]/[REAR] TRACK e RIM_OFFSET',
    'tip.camera': 'car.ini [GRAPHICS] e driver3d.ini',
    'tip.visual': 'luci, strumenti, specchietti, collider, LOD, tergicristalli...',
    'sum.need_both': 'Scegli entrambe le auto per continuare.',
    'sum.inplace': '%s si guiderà come la %s.',
    'sum.clone': "Viene creata un'auto nuova «%s». Sembra la %s e si guida come la %s.",
    'sum.parts_all': 'Viene copiata tutta la guida.',
    'sum.parts': 'Viene copiato solo: %s.',
    'sum.nothing': 'Niente è spuntato - spunta qualcosa al passo 3.',
    'sum.keeps': 'Mantiene la sua posizione della carrozzeria, carreggiata, vista abitacolo e luci.',
    'sum.keeps_some': 'Alcune impostazioni estetiche vengono dalla %s (vedi Altre opzioni).',
    'sum.backup': 'Prima viene fatto un backup.',
    'sum.original': "L'originale (%s) non viene toccata.",
    'sum.need_name': "Scrivi un nome per l'auto nuova.",
    'go': 'Scambia fisica  ➜',
    'working': 'In corso…',
    'pick.title': "Scegli un'auto",
    'pick.type': 'Scrivi per cercare:',
    'pick.ok': 'Scegli',
    'pick.cancel': 'Annulla',
    'pick.count': '%d auto',
    'packed_tag': '   [compressa]',
    'lib.title.engines': 'Motori',
    'lib.sub.engines': "Salva il motore di qualsiasi auto e montalo su un'altra.",
    'lib.title.tyres': 'Gomme',
    'lib.sub.tyres': "Salva le gomme di qualsiasi auto e montale su un'altra.",
    'lib.save.engines': "+  Salva il motore di un'auto",
    'lib.save.tyres': "+  Salva le gomme di un'auto",
    'lib.saved.engines': 'MOTORI SALVATI',
    'lib.saved.tyres': 'GOMME SALVATE',
    'lib.empty.engines': "Nessun motore salvato.\n\nClicca «Salva il motore di un'auto» per iniziare.",
    'lib.empty.tyres': "Nessun set di gomme salvato.\n\nClicca «Salva le gomme di un'auto» per iniziare.",
    'lib.pick': 'Scegline uno a sinistra per vederlo qui.',
    'lib.from': 'Da:  %s',
    'lib.sound_yes': '♪  Include il suono del motore',
    'lib.sound_no': 'Nessun suono salvato',
    'lib.saved_on': 'Salvato:  %s',
    'lib.put.engines': "Monta questo motore su un'auto…",
    'lib.put.tyres': "Monta queste gomme su un'auto…",
    'lib.use_sound': 'Cambia anche il suono del motore',
    'lib.delete': 'Elimina',
    'lib.open': 'Apri la cartella della libreria',
    'lib.tyres_note': "Viene salvata solo la fisica delle gomme - l'aspetto 3D delle ruote resta quello dell'auto.",
    'dlg.save_title': 'Salva nella libreria',
    'dlg.name': 'Nome:',
    'dlg.with_sound': 'Includi il suono del motore',
    'dlg.save': 'Salva',
    'bk.title': 'Backup',
    'bk.sub': "Ogni modifica crea prima un backup. Scegli un'auto per annullare una modifica.",
    'bk.cars': 'AUTO CON BACKUP',
    'bk.none': 'Ancora nessun backup.\n\nCompaiono qui dopo il tuo primo scambio.',
    'bk.pick': "Scegli un'auto a sinistra.",
    'bk.list': 'BACKUP DI %s',
    'bk.restore': 'Ripristina questo backup',
    'bk.delete': 'Elimina backup',
    'bk.confirm_restore': "Riportare «%s» com'era prima della modifica del %s?",
    'bk.confirm_delete': 'Eliminare il backup del %s?\n\nNon si può annullare.',
    'bk.what': 'Prima di: %s',
    'bk.unknown': 'una modifica',
    'bk.count': '%d backup',
    'bk.everything': 'tutto',
    'status.ready': 'Pronto.',
    'details_show': 'Dettagli ▴',
    'details_hide': 'Dettagli ▾',
    'g.engine': 'Motore',
    'g.sound': 'Suono del motore',
    'g.transmission': 'Trazione e differenziale',
    'g.gearbox': 'Cambio e frizione',
    'g.suspension': 'Sospensioni',
    'g.steering': 'Sterzo',
    'g.mass': 'Peso',
    'g.inertia': 'Inerzia',
    'g.tyres': 'Gomme',
    'g.brakes': 'Freni',
    'g.aero': 'Aero',
    'g.electronics': 'Elettronica (ABS/TC/ERS)',
    'g.fuel': 'Carburante',
    'g.setup': 'Limiti di assetto',
    'g.ai': 'Guida IA',
    'g.damage': 'Danni',
    'g.other': 'Tutto il resto',
    'm.same_car': 'Scegli due auto diverse.',
    'm.no_groups': 'Niente è spuntato da copiare.',
    'm.no_root': "Non trovo content\\cars in quella cartella. Scegli la tua cartella 'assettocorsa'.",
    'm.busy': 'Attendi, il lavoro precedente è ancora in corso.',
    'm.confirm_swap': 'Far guidare %s come la %s?\n\nPrima viene fatto un backup, quindi puoi annullare.',
    'm.confirm_clone': "Creare un'auto nuova «%s»?\n\nSembra la %s e si guida come la %s.",
    'm.ask_unpack': "«%s» è compressa (solo data.acd).\n\nEstrarla automaticamente? Il data.acd originale non viene modificato.",
    'm.cancel_unpack': "Annullato: '%s' non si può usare senza estrarla.",
    'm.done_swap': 'Fatto! Avvia il gioco e scegli «%s».',
    'm.failed': "Qualcosa è andato storto:\n%s\n\nL'auto è rimasta com'era.",
    'm.restored': "Ripristinato. L'auto è tornata com'era.",
    'm.lib_exists_engines': 'Un motore chiamato «%s» è già salvato. Sostituirlo?',
    'm.lib_exists_tyres': 'Un set di gomme chiamato «%s» è già salvato. Sostituirlo?',
    'm.lib_saved': '«%s» salvato.',
    'm.lib_applied': 'Fatto! «%s» è ora sulla %s.',
    'm.lib_confirm_apply': 'Montare «%s» sulla %s?\n\nPrima viene fatto un backup.',
    'm.lib_confirm_delete': 'Eliminare «%s» dalla libreria?',
    'm.need_name': 'Prima scrivi un nome.',
    'm.choose_root': "Prima indica all'app dov'è Assetto Corsa: clicca Cambia in basso a sinistra.",
    'log.found': '%d auto trovate.',
    'log.head': '=== Scambio fisica: %s  ->  %s ===',
    'log.groups': 'Copio: %s',
    'log.unpacked': "data.acd di '%s' estratto (%d file).",
    'log.backup': "Backup di '%s': %s",
    'log.acd': 'data.acd rinominato perché il gioco legga la nuova cartella data.',
    'log.clone': "Creata l'auto nuova '%s' (cartella %s).",
    'log.rename': "Nome nel gioco: '%s'.",
    'log.done': 'FATTO.',
    'log.restored': "'%s' ripristinata da %s.",
    'log.sound': "Suono del motore di '%s' installato (bank rinominato in %s.bank).",
    'log.sound_none': "  ! Nessun suono trovato per '%s' (servono sfx\\*.bank + GUIDs.txt) - suono invariato.",
    'log.sound_official': "  ! '%s' è un'auto ufficiale: il suo suono è anche in content\\sfx\\GUIDs.txt, il nuovo suono potrebbe non essere usato.",
    'log.lib_saved': "%s '%s' salvato nella libreria (%d file%s).",
    'log.lib_head': "=== Monto %s '%s' su %s ===",
    'log.with_sound': ', con suono',
    'nav.settings': 'Impostazioni',
    'set.title': 'Impostazioni',
    'set.sub': "Scegli la lingua e i colori dell'app.",
    'set.lang': 'LINGUA',
    'set.theme': 'TEMA COLORI',
    'set.custom': 'I TUOI COLORI',
    'set.custom_d': 'Clicca un colore per cambiarlo. Vedi subito la modifica.',
    'set.reset': 'Torna ai colori del tema',
    'set.pick_title': 'Scegli un colore',
    'col.accent': 'Accento - pulsanti ed evidenziazioni',
    'col.bg': 'Sfondo',
    'col.panel': 'Pannelli e schede',
    'col.fg': 'Testo',
    'theme.ember': 'Brace', 'theme.ocean': 'Oceano', 'theme.forest': 'Foresta',
    'theme.violet': 'Viola', 'theme.gold': 'Oro di mezzanotte', 'theme.red': 'Rosso corsa',
    'theme.light': 'Chiaro', 'theme.custom': 'Personalizzato',
    'log.stats': 'Dati di Content Manager aggiornati: %s.',
    'log.setups_none': "  Nessun assetto salvato trovato per '%s'.",
    'log.setups': "%d assetti salvati copiati da '%s'.",
    'log.tuned': 'Regolato: %s.',
    'log.packed': "'%s' compressa in data.acd (%d file). Ora il gioco legge data.acd.",
    'log.cleanup': '%d backup eliminati, liberati %s.',
    'm.tune_nothing': 'Niente da cambiare - prima sposta un cursore.',
    'm.pack_nodata': "Quest'auto non ha una cartella data da comprimere (è già compressa).",
    'm.no_original': "Quest'auto non ha backup, quindi è già originale.",
    'keep.tyresize': 'Mantieni la misura delle gomme (%s) - le ruote non galleggiano né affondano',
    'tip.tyresize': 'tyres.ini: RADIUS e RIM_RADIUS di ogni mescola',
    'opt.stats': 'Aggiorna i dati mostrati da Content Manager (potenza, peso…)',
    'tip.stats': 'ui_car.json: specs, grafici di potenza e coppia',
    'opt.setups': 'Copia gli assetti salvati della %s',
    'tip.setups': 'Documents\\Assetto Corsa\\setups',
    'preview_btn': 'Anteprima modifiche',
    'pv.title': 'Cosa cambia',
    'pv.col_now': '%s ora',
    'pv.col_after': 'Dopo lo scambio',
    'pv.col_donor': '%s',
    'pv.note_power': 'Potenza e coppia sono calcolate dai file del motore, quindi possono differire un po\' dal gioco.',
    'pv.tyre_kept': 'Misura gomme mantenuta: le gomme della %s sono %.0f mm più %s, le ruote avrebbero galleggiato o affondato.',
    'pv.tyre_diff': 'Attenzione: le gomme della %s sono %.0f mm più %s. Le ruote potrebbero galleggiare o affondare - spunta «Mantieni la misura delle gomme» in Altre opzioni.',
    'pv.track_diff': 'Attenzione: la carreggiata si allarga di %.0f mm - le ruote potrebbero sporgere dalla carrozzeria.',
    'pv.bigger': 'grandi',
    'pv.smaller': 'piccole',
    'pv.batch': 'Mostro la prima di %d auto.',
    'pv.swap_now': 'Scambia ora',
    'pv.close': 'Chiudi',
    'pv.loading': 'Calcolo delle modifiche…',
    'st.power': 'Potenza', 'st.torque': 'Coppia', 'st.weight': 'Peso', 'st.drive': 'Trazione',
    'st.gears': 'Marce', 'st.limiter': 'Limitatore', 'st.tyre': 'Gomme', 'st.tyre_radius': 'Raggio gomma',
    'st.wheelbase': 'Passo', 'st.track': 'Carreggiata ant.', 'st.steer_lock': 'Angolo di sterzo',
    'st.fuel': 'Serbatoio',
    'multi_pick': 'oppure scegli più auto…',
    'pick.multi_title': 'Scegli più auto',
    'pick.multi_ok': 'Scegli %d auto',
    'pick.multi_hint': "Clicca le auto per spuntarle, clicca di nuovo per togliere la spunta.",
    'pick.brand': 'Marca:',
    'pick.tag': 'Tipo:',
    'pick.all': 'Tutte',
    'pick.no_img': 'Nessuna immagine',
    'pick.pil': 'Installa Pillow per vedere le immagini delle auto.',
    'cars_n': '%d auto',
    'cars_more': 'e altre %d',
    'sum.batch': '%d auto si guideranno come la %s.',
    'sum.batch_clone': 'Vengono create %d auto nuove, ognuna si guida come la %s.',
    'res.inplace_n': 'Modifica queste %d auto',
    'res.clone_n': 'Crea %d auto nuove',
    'res.clone_auto': 'Ogni auto nuova si chiama «<auto> (%s)».',
    'm.confirm_batch': 'Far guidare %d auto come la %s?\n\nPrima viene fatto un backup di ognuna.',
    'm.confirm_batch_clone': 'Creare %d auto nuove che si guidano come la %s?\n\nLe originali non vengono toccate.',
    'm.done_batch': 'Fatto! %d su %d auto completate.',
    'm.batch_errors': 'Queste auto hanno avuto un problema:\n\n%s',
    'open_folder': 'Apri cartella',
    'nav.tune': 'Regolazioni e strumenti',
    'tune.title': 'Regolazioni e strumenti',
    'tune.sub': "Regola un'auto senza aprire file, oppure ricomprimila.",
    'tune.car': 'AUTO',
    'tune.pick': "Scegli l'auto da regolare…",
    'tune.loading': "Lettura dell'auto…",
    'tune.sliders': 'REGOLAZIONE RAPIDA',
    'tune.power': 'Potenza',
    'tune.weight': 'Peso',
    'tune.grip': 'Aderenza gomme',
    'tune.brakes': 'Potenza frenante',
    'tune.steer': 'Angolo di sterzo',
    'tune.apply': 'Applica regolazioni',
    'tune.reset': 'Azzera cursori',
    'tune.na': "non disponibile per quest'auto",
    'tune.note': 'Prima viene fatto un backup - annullalo nella pagina Backup.',
    'tune.done': 'Fatto! %s è regolata.',
    'tune.confirm': 'Applicare queste modifiche a %s?\n\n%s',
    'tune.tools': 'STRUMENTI',
    'tune.pack': 'Comprimi in data.acd',
    'tune.pack_d': "Rimette i file dell'auto in data.acd - per condividerla o per un server che controlla i file.",
    'tune.pack_confirm': 'Comprimere %s in data.acd?',
    'tune.packed': 'Fatto! %s è compressa.',
    'tune.open_d': "Apri la cartella dell'auto in Esplora file.",
    'bk.used': 'Tutti i backup occupano %s',
    'bk.cleanup': 'Pulisci…',
    'bk.original': "Torna all'originale",
    'bk.original_d': "Annulla tutte le modifiche mai fatte a quest'auto.",
    'bk.confirm_original': "Riportare «%s» com'era prima di qualsiasi modifica?",
    'cl.title': 'Pulisci i backup',
    'cl.keep': 'Quanti backup recenti tenere per ogni auto:',
    'cl.keep_orig': 'Tieni sempre il backup originale (il più vecchio)',
    'cl.go': 'Pulisci',
    'cl.done': '%d backup eliminati, liberati %s.',
    'set.setups': 'CARTELLA ASSETTI',
    'set.setups_none': 'Non trovata - clicca Cambia e scegli Documents\\Assetto Corsa\\setups',
}

STR["pt"] = {
    'lang_btn': 'Idioma',
    'nav.swap': 'Trocar física',
    'nav.engines': 'Motores',
    'nav.tyres': 'Pneus',
    'nav.backups': 'Backups',
    'game_folder': 'PASTA DO JOGO',
    'change': 'Alterar',
    'folder_ok': '✓  %d carros encontrados',
    'folder_bad': '✗  Não encontrada - clique em Alterar',
    'pick_root': 'Escolha sua pasta assettocorsa',
    'swap.title': 'Trocar física',
    'swap.sub': 'Faça um carro dirigir exatamente como outro, mantendo o próprio visual.',
    'card.donor': '1   COPIAR A DIRIGIBILIDADE DE',
    'card.donor_hint': 'o carro cuja dirigibilidade você quer',
    'card.body': '2   PARA ESTE CARRO',
    'card.body_hint': 'o carro que recebe a nova dirigibilidade',
    'choose_car': 'Escolher um carro…',
    'change_car': 'Trocar',
    'badge.ready': '●  Pronto',
    'badge.packed': '●  Compactado (data.acd) - descompacta sozinho',
    'step3': '3   O QUE COPIAR',
    'preset.all': 'Tudo',
    'preset.all_d': 'Todo o comportamento.\nRecomendado.',
    'preset.engine': 'Motor e câmbio',
    'preset.engine_d': 'Potência, som,\nmarchas e tração.',
    'preset.handling': 'Dirigibilidade',
    'preset.handling_d': 'Suspensão, pneus, direção,\nfreios, aero e peso.',
    'preset.custom': 'Escolher eu mesmo',
    'preset.custom_d': 'Marque exatamente\no que você quer.',
    'step4': '4   O QUE FAZER',
    'res.inplace': 'Alterar %s',
    'res.inplace_d': 'Primeiro é feito um backup.\nDesfaça quando quiser na página Backups.',
    'res.clone': 'Criar um carro novo',
    'res.clone_d': '%s continua exatamente como está.\nO carro novo aparece na sua lista.',
    'car2': 'carro 2',
    'car1': 'carro 1',
    'clone_name_lbl': 'Nome do carro novo:',
    'new_name_lbl': 'Novo nome no jogo (opcional):',
    'more_show': '▸  Mais opções',
    'more_hide': '▾  Mais opções',
    'keep.geometry': 'Manter a posição da carroceria e das rodas (%s)',
    'keep.track': 'Manter a bitola (%s) - as rodas ficam dentro da carroceria',
    'keep.camera': 'Manter a visão do cockpit e a posição do piloto (%s)',
    'keep.visual': 'Manter luzes, painel e retrovisores (%s)',
    'tip.geometry': 'car.ini: GRAPHICS_OFFSET, GRAPHICS_PITCH_ROTATION\nsuspensions.ini: WHEELBASE, CG_LOCATION, [GRAPHICS_OFFSETS],\n[FRONT]/[REAR] BASEY + BASE_R_OFFSET',
    'tip.track': 'suspensions.ini: [FRONT]/[REAR] TRACK e RIM_OFFSET',
    'tip.camera': 'car.ini [GRAPHICS] e driver3d.ini',
    'tip.visual': 'luzes, instrumentos, retrovisores, colliders, LODs, limpadores...',
    'sum.need_both': 'Escolha os dois carros para continuar.',
    'sum.inplace': '%s vai dirigir como o %s.',
    'sum.clone': 'Um carro novo “%s” é criado. Ele tem o visual do %s e dirige como o %s.',
    'sum.parts_all': 'Toda a dirigibilidade é copiada.',
    'sum.parts': 'Só isto é copiado: %s.',
    'sum.nothing': 'Nada está marcado - marque algo no passo 3.',
    'sum.keeps': 'Ele mantém a própria posição da carroceria, bitola, visão do cockpit e luzes.',
    'sum.keeps_some': 'Algumas configurações visuais vêm do %s (veja Mais opções).',
    'sum.backup': 'Primeiro é feito um backup.',
    'sum.original': 'O original (%s) não é alterado.',
    'sum.need_name': 'Digite um nome para o carro novo.',
    'go': 'Trocar física  ➜',
    'working': 'Trabalhando…',
    'pick.title': 'Escolher um carro',
    'pick.type': 'Digite para buscar:',
    'pick.ok': 'Escolher',
    'pick.cancel': 'Cancelar',
    'pick.count': '%d carros',
    'packed_tag': '   [compactado]',
    'lib.title.engines': 'Motores',
    'lib.sub.engines': 'Salve o motor de qualquer carro e coloque em qualquer outro.',
    'lib.title.tyres': 'Pneus',
    'lib.sub.tyres': 'Salve os pneus de qualquer carro e coloque em qualquer outro.',
    'lib.save.engines': '+  Salvar o motor de um carro',
    'lib.save.tyres': '+  Salvar os pneus de um carro',
    'lib.saved.engines': 'MOTORES SALVOS',
    'lib.saved.tyres': 'PNEUS SALVOS',
    'lib.empty.engines': 'Nenhum motor salvo ainda.\n\nClique em “Salvar o motor de um carro” para começar.',
    'lib.empty.tyres': 'Nenhum jogo de pneus salvo ainda.\n\nClique em “Salvar os pneus de um carro” para começar.',
    'lib.pick': 'Escolha um à esquerda para ver aqui.',
    'lib.from': 'De:  %s',
    'lib.sound_yes': '♪  Inclui o som do motor',
    'lib.sound_no': 'Sem som salvo',
    'lib.saved_on': 'Salvo:  %s',
    'lib.put.engines': 'Colocar este motor em um carro…',
    'lib.put.tyres': 'Colocar estes pneus em um carro…',
    'lib.use_sound': 'Trocar também o som do motor',
    'lib.delete': 'Excluir',
    'lib.open': 'Abrir a pasta da biblioteca',
    'lib.tyres_note': 'Só a física dos pneus é salva - o visual 3D das rodas continua sendo o do carro.',
    'dlg.save_title': 'Salvar na biblioteca',
    'dlg.name': 'Nome:',
    'dlg.with_sound': 'Incluir o som do motor',
    'dlg.save': 'Salvar',
    'bk.title': 'Backups',
    'bk.sub': 'Toda alteração faz um backup antes. Escolha um carro para desfazer uma alteração.',
    'bk.cars': 'CARROS COM BACKUPS',
    'bk.none': 'Nenhum backup ainda.\n\nEles aparecem aqui depois da sua primeira troca.',
    'bk.pick': 'Escolha um carro à esquerda.',
    'bk.list': 'BACKUPS DE %s',
    'bk.restore': 'Restaurar este backup',
    'bk.delete': 'Excluir backup',
    'bk.confirm_restore': 'Deixar “%s” como estava antes da alteração de %s?',
    'bk.confirm_delete': 'Excluir o backup de %s?\n\nIsso não pode ser desfeito.',
    'bk.what': 'Antes de: %s',
    'bk.unknown': 'uma alteração',
    'bk.count': '%d backups',
    'bk.everything': 'tudo',
    'status.ready': 'Pronto.',
    'details_show': 'Detalhes ▴',
    'details_hide': 'Detalhes ▾',
    'g.engine': 'Motor',
    'g.sound': 'Som do motor',
    'g.transmission': 'Tração e diferencial',
    'g.gearbox': 'Câmbio e embreagem',
    'g.suspension': 'Suspensão',
    'g.steering': 'Direção',
    'g.mass': 'Peso',
    'g.inertia': 'Inércia',
    'g.tyres': 'Pneus',
    'g.brakes': 'Freios',
    'g.aero': 'Aero',
    'g.electronics': 'Eletrônica (ABS/TC/ERS)',
    'g.fuel': 'Combustível',
    'g.setup': 'Limites de acerto',
    'g.ai': 'Pilotagem da IA',
    'g.damage': 'Danos',
    'g.other': 'Todo o resto',
    'm.same_car': 'Escolha dois carros diferentes.',
    'm.no_groups': 'Nada está marcado para copiar.',
    'm.no_root': "Não encontrei content\\cars nessa pasta. Escolha sua pasta 'assettocorsa'.",
    'm.busy': 'Aguarde, o trabalho anterior ainda está rodando.',
    'm.confirm_swap': 'Fazer %s dirigir como o %s?\n\nPrimeiro é feito um backup, então dá para desfazer.',
    'm.confirm_clone': 'Criar um carro novo “%s”?\n\nEle tem o visual do %s e dirige como o %s.',
    'm.ask_unpack': '“%s” está compactado (só data.acd).\n\nDescompactar automaticamente? O data.acd original não é alterado.',
    'm.cancel_unpack': "Cancelado: '%s' não pode ser usado sem descompactar.",
    'm.done_swap': 'Pronto! Abra o jogo e escolha “%s”.',
    'm.failed': 'Algo deu errado:\n%s\n\nO carro ficou como estava.',
    'm.restored': 'Restaurado. O carro voltou a ser como era.',
    'm.lib_exists_engines': 'Já existe um motor chamado “%s”. Substituir?',
    'm.lib_exists_tyres': 'Já existe um jogo de pneus chamado “%s”. Substituir?',
    'm.lib_saved': '“%s” salvo.',
    'm.lib_applied': 'Pronto! “%s” agora está no %s.',
    'm.lib_confirm_apply': 'Colocar “%s” no %s?\n\nPrimeiro é feito um backup.',
    'm.lib_confirm_delete': 'Excluir “%s” da biblioteca?',
    'm.need_name': 'Digite um nome primeiro.',
    'm.choose_root': 'Primeiro diga ao app onde está o Assetto Corsa: clique em Alterar no canto inferior esquerdo.',
    'log.found': '%d carros encontrados.',
    'log.head': '=== Trocando física: %s  ->  %s ===',
    'log.groups': 'Copiando: %s',
    'log.unpacked': "data.acd de '%s' descompactado (%d arquivos).",
    'log.backup': "Backup de '%s': %s",
    'log.acd': 'data.acd renomeado para o jogo ler a nova pasta data.',
    'log.clone': "Carro novo '%s' criado (pasta %s).",
    'log.rename': "Nome no jogo: '%s'.",
    'log.done': 'PRONTO.',
    'log.restored': "'%s' restaurado de %s.",
    'log.sound': "Som do motor de '%s' instalado (bank renomeado para %s.bank).",
    'log.sound_none': "  ! Nenhum som encontrado para '%s' (precisa de sfx\\*.bank + GUIDs.txt) - som não alterado.",
    'log.sound_official': "  ! '%s' é um carro oficial: o som dele também está em content\\sfx\\GUIDs.txt, o som novo pode não ser usado.",
    'log.lib_saved': "%s '%s' salvo na biblioteca (%d arquivos%s).",
    'log.lib_head': "=== Colocando %s '%s' em %s ===",
    'log.with_sound': ', com som',
    'nav.settings': 'Configurações',
    'set.title': 'Configurações',
    'set.sub': 'Escolha o idioma e as cores do app.',
    'set.lang': 'IDIOMA',
    'set.theme': 'TEMA DE CORES',
    'set.custom': 'SUAS PRÓPRIAS CORES',
    'set.custom_d': 'Clique numa cor para trocá-la. Você vê a mudança na hora.',
    'set.reset': 'Voltar às cores do tema',
    'set.pick_title': 'Escolha uma cor',
    'col.accent': 'Destaque - botões e realces',
    'col.bg': 'Fundo',
    'col.panel': 'Painéis e cartões',
    'col.fg': 'Texto',
    'theme.ember': 'Brasa', 'theme.ocean': 'Oceano', 'theme.forest': 'Floresta',
    'theme.violet': 'Violeta', 'theme.gold': 'Ouro da meia-noite', 'theme.red': 'Vermelho corrida',
    'theme.light': 'Claro', 'theme.custom': 'Personalizado',
    'log.stats': 'Dados do Content Manager atualizados: %s.',
    'log.setups_none': "  Nenhum acerto salvo encontrado para '%s'.",
    'log.setups': "%d acertos salvos copiados de '%s'.",
    'log.tuned': 'Ajustado: %s.',
    'log.packed': "'%s' compactado em data.acd (%d arquivos). Agora o jogo lê o data.acd.",
    'log.cleanup': '%d backups excluídos, %s liberados.',
    'm.tune_nothing': 'Nada para mudar - mova um controle primeiro.',
    'm.pack_nodata': 'Este carro não tem pasta data para compactar (já está compactado).',
    'm.no_original': 'Este carro não tem backups, então já é o original.',
    'keep.tyresize': 'Manter o tamanho dos pneus (%s) - as rodas não flutuam nem afundam',
    'tip.tyresize': 'tyres.ini: RADIUS e RIM_RADIUS de cada composto',
    'opt.stats': 'Atualizar os dados que o Content Manager mostra (potência, peso…)',
    'tip.stats': 'ui_car.json: specs, gráficos de potência e torque',
    'opt.setups': 'Copiar os acertos salvos do %s',
    'tip.setups': 'Documents\\Assetto Corsa\\setups',
    'preview_btn': 'Ver mudanças',
    'pv.title': 'O que muda',
    'pv.col_now': '%s agora',
    'pv.col_after': 'Depois da troca',
    'pv.col_donor': '%s',
    'pv.note_power': 'Potência e torque são calculados a partir dos arquivos do motor, então podem diferir um pouco do jogo.',
    'pv.tyre_kept': 'Tamanho dos pneus mantido: os pneus do %s são %.0f mm %s, então as rodas iriam flutuar ou afundar.',
    'pv.tyre_diff': 'Cuidado: os pneus do %s são %.0f mm %s. As rodas podem flutuar ou afundar - marque “Manter o tamanho dos pneus” em Mais opções.',
    'pv.track_diff': 'Cuidado: a bitola fica %.0f mm mais larga - as rodas podem sair para fora da carroceria.',
    'pv.bigger': 'maiores',
    'pv.smaller': 'menores',
    'pv.batch': 'Mostrando o primeiro de %d carros.',
    'pv.swap_now': 'Trocar agora',
    'pv.close': 'Fechar',
    'pv.loading': 'Calculando as mudanças…',
    'st.power': 'Potência', 'st.torque': 'Torque', 'st.weight': 'Peso', 'st.drive': 'Tração',
    'st.gears': 'Marchas', 'st.limiter': 'Corte de giro', 'st.tyre': 'Pneus', 'st.tyre_radius': 'Raio do pneu',
    'st.wheelbase': 'Entre-eixos', 'st.track': 'Bitola dianteira', 'st.steer_lock': 'Ângulo do volante',
    'st.fuel': 'Tanque',
    'multi_pick': 'ou escolher vários carros…',
    'pick.multi_title': 'Escolher vários carros',
    'pick.multi_ok': 'Escolher %d carros',
    'pick.multi_hint': 'Clique nos carros para marcar, clique de novo para desmarcar.',
    'pick.brand': 'Marca:',
    'pick.tag': 'Tipo:',
    'pick.all': 'Todos',
    'pick.no_img': 'Sem imagem',
    'pick.pil': 'Instale o Pillow para ver as imagens dos carros.',
    'cars_n': '%d carros',
    'cars_more': 'e mais %d',
    'sum.batch': '%d carros vão dirigir como o %s.',
    'sum.batch_clone': '%d carros novos são criados, cada um dirige como o %s.',
    'res.inplace_n': 'Alterar estes %d carros',
    'res.clone_n': 'Criar %d carros novos',
    'res.clone_auto': 'Cada carro novo se chama “<carro> (%s)”.',
    'm.confirm_batch': 'Fazer %d carros dirigirem como o %s?\n\nPrimeiro é feito um backup de cada um.',
    'm.confirm_batch_clone': 'Criar %d carros novos que dirigem como o %s?\n\nOs originais não são alterados.',
    'm.done_batch': 'Pronto! %d de %d carros concluídos.',
    'm.batch_errors': 'Estes carros tiveram um problema:\n\n%s',
    'open_folder': 'Abrir pasta',
    'nav.tune': 'Ajustes e ferramentas',
    'tune.title': 'Ajustes e ferramentas',
    'tune.sub': 'Ajuste um carro sem abrir arquivos, ou compacte de novo.',
    'tune.car': 'CARRO',
    'tune.pick': 'Escolher o carro para ajustar…',
    'tune.loading': 'Lendo o carro…',
    'tune.sliders': 'AJUSTE RÁPIDO',
    'tune.power': 'Potência',
    'tune.weight': 'Peso',
    'tune.grip': 'Aderência dos pneus',
    'tune.brakes': 'Força de frenagem',
    'tune.steer': 'Ângulo do volante',
    'tune.apply': 'Aplicar ajustes',
    'tune.reset': 'Zerar controles',
    'tune.na': 'não disponível para este carro',
    'tune.note': 'Primeiro é feito um backup - desfaça na página Backups.',
    'tune.done': 'Pronto! %s está ajustado.',
    'tune.confirm': 'Aplicar estas mudanças em %s?\n\n%s',
    'tune.tools': 'FERRAMENTAS',
    'tune.pack': 'Compactar em data.acd',
    'tune.pack_d': 'Coloca os arquivos do carro de volta no data.acd - para compartilhar ou para um servidor que confere os arquivos.',
    'tune.pack_confirm': 'Compactar %s em data.acd?',
    'tune.packed': 'Pronto! %s está compactado.',
    'tune.open_d': 'Abrir a pasta do carro no Explorador.',
    'bk.used': 'Todos os backups ocupam %s',
    'bk.cleanup': 'Limpar…',
    'bk.original': 'Voltar ao original',
    'bk.original_d': 'Desfaz todas as alterações já feitas neste carro.',
    'bk.confirm_original': 'Deixar “%s” como era antes de qualquer alteração?',
    'cl.title': 'Limpar backups',
    'cl.keep': 'Quantos backups recentes manter de cada carro:',
    'cl.keep_orig': 'Sempre manter o backup original (o mais antigo)',
    'cl.go': 'Limpar',
    'cl.done': '%d backups excluídos e %s liberados.',
    'set.setups': 'PASTA DE ACERTOS',
    'set.setups_none': 'Não encontrada - clique em Alterar e escolha Documents\\Assetto Corsa\\setups',
}
STR["en"].update({"log.acd_preferred": "  '%s' has both data.acd and a data folder - using data.acd, like the game does.",
    "log.acd_fallback": "  Could not read the data.acd of '%s' - using its data folder instead.",
    "m.incomplete": "The physics files of '%s' look incomplete (missing: %s).\n\nThe game is probably using a different copy of them. Nothing was changed - try unpacking the car again in Content Manager, or reinstall the car."})
STR["fr"].update({"log.acd_preferred": "  '%s' a un data.acd et un dossier data - utilisation de data.acd, comme le jeu.",
    "log.acd_fallback": "  Impossible de lire le data.acd de '%s' - utilisation de son dossier data.",
    "m.incomplete": "Les fichiers de physique de '%s' semblent incomplets (manque : %s).\n\nLe jeu utilise probablement une autre copie. Rien n'a été modifié - décompressez à nouveau la voiture dans Content Manager, ou réinstallez-la."})
STR["es"].update({"log.acd_preferred": "  '%s' tiene data.acd y una carpeta data - se usa data.acd, como el juego.",
    "log.acd_fallback": "  No se pudo leer el data.acd de '%s' - se usa su carpeta data.",
    "m.incomplete": "Los archivos de física de '%s' parecen incompletos (falta: %s).\n\nEl juego probablemente usa otra copia. No se cambió nada - vuelve a desempaquetar el coche en Content Manager o reinstálalo."})
STR["it"].update({"log.acd_preferred": "  '%s' ha sia data.acd sia una cartella data - uso data.acd, come il gioco.",
    "log.acd_fallback": "  Impossibile leggere il data.acd di '%s' - uso la sua cartella data.",
    "m.incomplete": "I file di fisica di '%s' sembrano incompleti (manca: %s).\n\nIl gioco probabilmente usa un'altra copia. Non è stato cambiato nulla - estrai di nuovo l'auto in Content Manager o reinstallala."})
STR["pt"].update({"log.acd_preferred": "  '%s' tem data.acd e uma pasta data - usando data.acd, como o jogo.",
    "log.acd_fallback": "  Não foi possível ler o data.acd de '%s' - usando a pasta data.",
    "m.incomplete": "Os arquivos de física de '%s' parecem incompletos (falta: %s).\n\nO jogo provavelmente usa outra cópia. Nada foi alterado - descompacte o carro de novo no Content Manager ou reinstale o carro."})
STR["ru"].update({"log.acd_preferred": "  У '%s' есть и data.acd, и папка data - используется data.acd, как в игре.",
    "log.acd_fallback": "  Не удалось прочитать data.acd машины '%s' - используется папка data.",
    "m.incomplete": "Файлы физики '%s' выглядят неполными (нет: %s).\n\nВероятно, игра использует другую копию. Ничего не изменено - распакуйте машину заново в Content Manager или переустановите её."})


_S44 = {
 "en": {
  "bk.no_backup_tag": "no backup",
  "bk.none_for": "No backups for this car.",
  "bk.acd_found": "Its original data.acd is still here, so the car can be fully reset to how it was.",
  "bk.no_original": "No original copy is left in the car's folder. Use “Remove swapped files”, then reinstall the car into an empty folder.",
  "bk.factory": "Factory reset",
  "bk.factory_d": "Puts the car back to how it was before any change.",
  "bk.remove": "Remove swapped files",
  "bk.remove_d": "Moves every file this app added out of the car's folder, ready for a clean reinstall. Nothing is deleted.",
  "bk.confirm_factory": "Reset “%s” to how it was before any change?",
  "bk.confirm_remove": "Move all swapped files out of “%s”?\n\nReinstall the car afterwards, or it may not load. The files are kept in:\n%s",
  "bk.removed": "Done. Now reinstall “%s”.\n\nThe removed files are kept in:\n%s",
  "bk.confirm_delete_original": "This is the oldest backup - the car's original.\n\nWithout it, “Back to original” can't fully restore the car. Delete it anyway?",
  "log.factory": "Reset '%s' to its original.",
  "log.removed": "Moved the swapped files of '%s' to %s.",
  "m.no_original2": "No original copy of '%s' was found. Use “Remove swapped files”, then reinstall the car.",
 },
 "fr": {
  "bk.no_backup_tag": "pas de sauvegarde",
  "bk.none_for": "Aucune sauvegarde pour cette voiture.",
  "bk.acd_found": "Son data.acd d'origine est toujours là, la voiture peut donc être entièrement remise d'origine.",
  "bk.no_original": "Aucune copie d'origine dans le dossier de la voiture. Utilisez « Retirer les fichiers échangés », puis réinstallez la voiture dans un dossier vide.",
  "bk.factory": "Remise d'origine",
  "bk.factory_d": "Remet la voiture comme avant toute modification.",
  "bk.remove": "Retirer les fichiers échangés",
  "bk.remove_d": "Sort du dossier de la voiture tous les fichiers ajoutés par l'app, pour une réinstallation propre. Rien n'est supprimé.",
  "bk.confirm_factory": "Remettre « %s » comme avant toute modification ?",
  "bk.confirm_remove": "Retirer tous les fichiers échangés de « %s » ?\n\nRéinstallez ensuite la voiture, sinon elle risque de ne pas se charger. Les fichiers sont gardés dans :\n%s",
  "bk.removed": "Terminé. Réinstallez maintenant « %s ».\n\nLes fichiers retirés sont gardés dans :\n%s",
  "bk.confirm_delete_original": "C'est la plus ancienne sauvegarde - l'origine de la voiture.\n\nSans elle, « Revenir à l'origine » ne peut pas tout restaurer. La supprimer quand même ?",
  "log.factory": "'%s' remise d'origine.",
  "log.removed": "Fichiers échangés de '%s' déplacés vers %s.",
  "m.no_original2": "Aucune copie d'origine de '%s' trouvée. Utilisez « Retirer les fichiers échangés », puis réinstallez la voiture.",
 },
 "es": {
  "bk.no_backup_tag": "sin copia",
  "bk.none_for": "No hay copias de este coche.",
  "bk.acd_found": "Su data.acd original sigue aquí, así que el coche puede volver por completo a como era.",
  "bk.no_original": "No queda ninguna copia original en la carpeta del coche. Usa «Quitar archivos cambiados» y reinstala el coche en una carpeta vacía.",
  "bk.factory": "Restablecer de fábrica",
  "bk.factory_d": "Deja el coche como estaba antes de cualquier cambio.",
  "bk.remove": "Quitar archivos cambiados",
  "bk.remove_d": "Saca de la carpeta del coche todos los archivos que añadió la app, para una reinstalación limpia. No se borra nada.",
  "bk.confirm_factory": "¿Dejar «%s» como estaba antes de cualquier cambio?",
  "bk.confirm_remove": "¿Quitar todos los archivos cambiados de «%s»?\n\nDespués reinstala el coche o puede que no cargue. Los archivos se guardan en:\n%s",
  "bk.removed": "Hecho. Ahora reinstala «%s».\n\nLos archivos quitados se guardan en:\n%s",
  "bk.confirm_delete_original": "Esta es la copia más antigua: el original del coche.\n\nSin ella, «Volver al original» no puede restaurarlo del todo. ¿Borrarla igualmente?",
  "log.factory": "'%s' restablecido al original.",
  "log.removed": "Archivos cambiados de '%s' movidos a %s.",
  "m.no_original2": "No se encontró ninguna copia original de '%s'. Usa «Quitar archivos cambiados» y reinstala el coche.",
 },
 "it": {
  "bk.no_backup_tag": "nessun backup",
  "bk.none_for": "Nessun backup per quest'auto.",
  "bk.acd_found": "Il suo data.acd originale è ancora qui, quindi l'auto può tornare del tutto com'era.",
  "bk.no_original": "Nella cartella dell'auto non c'è più una copia originale. Usa «Rimuovi file scambiati» e reinstalla l'auto in una cartella vuota.",
  "bk.factory": "Ripristino di fabbrica",
  "bk.factory_d": "Riporta l'auto com'era prima di qualsiasi modifica.",
  "bk.remove": "Rimuovi file scambiati",
  "bk.remove_d": "Sposta fuori dalla cartella dell'auto tutti i file aggiunti dall'app, per una reinstallazione pulita. Non viene cancellato nulla.",
  "bk.confirm_factory": "Riportare «%s» com'era prima di qualsiasi modifica?",
  "bk.confirm_remove": "Spostare tutti i file scambiati fuori da «%s»?\n\nDopo reinstalla l'auto, altrimenti potrebbe non caricarsi. I file vengono tenuti in:\n%s",
  "bk.removed": "Fatto. Ora reinstalla «%s».\n\nI file rimossi sono tenuti in:\n%s",
  "bk.confirm_delete_original": "Questo è il backup più vecchio: l'originale dell'auto.\n\nSenza di esso, «Torna all'originale» non può ripristinare del tutto l'auto. Eliminarlo comunque?",
  "log.factory": "'%s' riportata all'originale.",
  "log.removed": "File scambiati di '%s' spostati in %s.",
  "m.no_original2": "Nessuna copia originale di '%s' trovata. Usa «Rimuovi file scambiati» e reinstalla l'auto.",
 },
 "pt": {
  "bk.no_backup_tag": "sem backup",
  "bk.none_for": "Nenhum backup para este carro.",
  "bk.acd_found": "O data.acd original ainda está aqui, então o carro pode voltar totalmente a ser como era.",
  "bk.no_original": "Não sobrou nenhuma cópia original na pasta do carro. Use “Remover arquivos trocados” e reinstale o carro numa pasta vazia.",
  "bk.factory": "Restaurar de fábrica",
  "bk.factory_d": "Deixa o carro como era antes de qualquer alteração.",
  "bk.remove": "Remover arquivos trocados",
  "bk.remove_d": "Tira da pasta do carro todos os arquivos que o app adicionou, para uma reinstalação limpa. Nada é excluído.",
  "bk.confirm_factory": "Deixar “%s” como era antes de qualquer alteração?",
  "bk.confirm_remove": "Tirar todos os arquivos trocados de “%s”?\n\nDepois reinstale o carro, senão ele pode não carregar. Os arquivos ficam guardados em:\n%s",
  "bk.removed": "Pronto. Agora reinstale “%s”.\n\nOs arquivos removidos ficam guardados em:\n%s",
  "bk.confirm_delete_original": "Este é o backup mais antigo: o original do carro.\n\nSem ele, “Voltar ao original” não consegue restaurar o carro por completo. Excluir mesmo assim?",
  "log.factory": "'%s' restaurado ao original.",
  "log.removed": "Arquivos trocados de '%s' movidos para %s.",
  "m.no_original2": "Nenhuma cópia original de '%s' foi encontrada. Use “Remover arquivos trocados” e reinstale o carro.",
 },
 "ru": {
  "bk.no_backup_tag": "нет копии",
  "bk.none_for": "Для этой машины нет резервных копий.",
  "bk.acd_found": "Её оригинальный data.acd всё ещё здесь, поэтому машину можно полностью вернуть к исходному виду.",
  "bk.no_original": "В папке машины не осталось оригинальной копии. Нажмите «Убрать заменённые файлы» и переустановите машину в пустую папку.",
  "bk.factory": "Сброс к заводским",
  "bk.factory_d": "Возвращает машину к состоянию до любых изменений.",
  "bk.remove": "Убрать заменённые файлы",
  "bk.remove_d": "Переносит из папки машины все файлы, добавленные приложением, для чистой переустановки. Ничего не удаляется.",
  "bk.confirm_factory": "Вернуть «%s» к состоянию до любых изменений?",
  "bk.confirm_remove": "Убрать все заменённые файлы из «%s»?\n\nПотом переустановите машину, иначе она может не загрузиться. Файлы сохранятся в:\n%s",
  "bk.removed": "Готово. Теперь переустановите «%s».\n\nУбранные файлы сохранены в:\n%s",
  "bk.confirm_delete_original": "Это самая старая копия - оригинал машины.\n\nБез неё «Вернуть оригинал» не сможет полностью восстановить машину. Всё равно удалить?",
  "log.factory": "'%s' возвращена к оригиналу.",
  "log.removed": "Заменённые файлы '%s' перенесены в %s.",
  "m.no_original2": "Оригинальная копия '%s' не найдена. Нажмите «Убрать заменённые файлы» и переустановите машину.",
 },
}
for _L, _d in _S44.items():
    STR[_L].update(_d)
STR["en"]["bk.cars"] = "CHANGED CARS"
STR["fr"]["bk.cars"] = "VOITURES MODIFIÉES"
STR["es"]["bk.cars"] = "COCHES CAMBIADOS"
STR["it"]["bk.cars"] = "AUTO MODIFICATE"
STR["pt"]["bk.cars"] = "CARROS ALTERADOS"
STR["ru"]["bk.cars"] = "ИЗМЕНЁННЫЕ МАШИНЫ"



def tr(key, *args):
    s = STR.get(LANG[0], {}).get(key) or STR["en"].get(key, key)
    return s % args if args else s


# =============================================================================
# Physics groups and who owns which file / section / key
# =============================================================================
PHYSICS_GROUPS = ["engine", "sound", "transmission", "gearbox", "suspension", "steering",
                  "mass", "inertia", "tyres", "brakes", "aero", "electronics", "fuel",
                  "setup", "ai", "damage", "other"]
KEEP_OPTIONS = ["geometry", "track", "tyresize", "camera", "visual"]

VISUAL_FILES = [
    "lights.ini", "digital_instruments.ini", "analog_instruments.ini", "dash_cam.ini",
    "mirrors.ini", "cameras.ini", "colliders.ini", "blurred_objects.ini", "lods.ini",
    "wing_animations.ini", "extra_animations.ini", "proview_nodes.ini",
    "ambient_shadows.ini", "flames.ini", "wipers.ini",
]
VISUAL_PATTERNS = ["analog_*.ini", "digital_*.ini"]

# ordered: first match wins
FILE_RULES = [
    ("car.ini", "other"),
    ("engine.ini", "engine"),
    ("ctrl_turbo*.ini", "engine"),
    ("drivetrain.ini", "transmission"),
    ("suspensions.ini", "suspension"),
    ("tyres.ini", "tyres"),
    ("brakes.ini", "brakes"),
    ("aero.ini", "aero"),
    ("drs.ini", "aero"),
    ("electronics.ini", "electronics"),
    ("ers.ini", "electronics"),
    ("kers.ini", "electronics"),
    ("ctrl_*.ini", "electronics"),
    ("setup.ini", "setup"),
    ("ai.ini", "ai"),
    ("fuel_cons.ini", "fuel"),
    ("damage.ini", "damage"),
    ("sounds.ini", "sound"),
    ("driver3d.ini", "camera"),
]

SECTION_RULES = {
    "car.ini": [("HEADER", "other"), ("INFO", "name"), ("GRAPHICS", "camera"),
                ("CONTROLS", "steering"), ("FUEL", "fuel"), ("FUELTANK", "fuel"),
                ("RIDE", "suspension")],
    "drivetrain.ini": [("GEARS", "gearbox"), ("GEARBOX", "gearbox"), ("CLUTCH", "gearbox"),
                       ("AUTOCLUTCH", "gearbox"), ("AUTOBLIP", "gearbox"),
                       ("AUTO_SHIFTER", "gearbox"), ("DOWNSHIFT_PROTECTION", "gearbox"),
                       ("DAMAGE", "damage")],
    "engine.ini": [("DAMAGE", "damage")],
    "suspensions.ini": [("GRAPHICS_OFFSETS", "geometry")],
}

KEY_RULES = {
    "car.ini": [("BASIC", "TOTALMASS", "mass"), ("BASIC", "INERTIA", "inertia"),
                ("BASIC", "GRAPHICS_OFFSET", "geometry"),
                ("BASIC", "GRAPHICS_PITCH_ROTATION", "geometry")],
    "suspensions.ini": [("BASIC", "WHEELBASE", "geometry"), ("BASIC", "CG_LOCATION", "geometry"),
                        ("FRONT", "BASEY", "geometry"), ("REAR", "BASEY", "geometry"),
                        ("FRONT", "BASE_R_OFFSET", "geometry"), ("REAR", "BASE_R_OFFSET", "geometry"),
                        ("FRONT", "TRACK", "track"), ("REAR", "TRACK", "track"),
                        ("FRONT", "RIM_OFFSET", "track"), ("REAR", "RIM_OFFSET", "track")],
}

# files that stay when the donor simply doesn't have them
NEVER_REMOVE = {"sounds.ini", "car.ini"}

LOUD_GROUPS = {"geometry", "track"}   # log every key change for these


def file_owner(name):
    n = name.lower()
    for pat, g in FILE_RULES:
        if fnmatch.fnmatch(n, pat):
            return g
    if n in VISUAL_FILES or any(fnmatch.fnmatch(n, p) for p in VISUAL_PATTERNS):
        return "visual"
    return "other"


def make_take(groups, keeps):
    groups = set(groups)

    def take(g):
        if g == "name":
            return False
        if g in ("geometry", "track"):
            return "suspension" in groups and not keeps.get(g, True)
        if g in ("camera", "visual"):
            return not keeps.get(g, True)
        return g in groups
    return take


# =============================================================================
# INI helpers (line based, keeps comments/formatting; text is latin-1 so bytes survive)
# =============================================================================
SECTION_RE = re.compile(r"^\s*\[([^\]]+)\]")


def to_lines(b):
    return b.decode("latin-1").splitlines(keepends=True)


def from_lines(lines):
    return "".join(lines).encode("latin-1")


def eol_of(lines):
    for l in lines:
        if l.endswith("\r\n"):
            return "\r\n"
        if l.endswith("\n"):
            return "\n"
    return "\r\n"


def split_comment(text):
    cut = len(text)
    for mark in (";", "//"):
        i = text.find(mark)
        if i != -1 and i < cut:
            cut = i
    value = text[:cut]
    stripped = value.rstrip()
    return stripped, text[len(stripped):]


def section_of(line):
    m = SECTION_RE.match(line)
    return m.group(1).strip().upper() if m else None


def find_key(lines, section, key):
    cur = None
    section, key = section.upper(), key.upper()
    for i, line in enumerate(lines):
        s = section_of(line)
        if s is not None:
            cur = s
            continue
        if cur == section and "=" in line:
            if line.split("=", 1)[0].strip().upper() == key:
                return i
    return None


def section_range(lines, section):
    section = section.upper()
    start = None
    for i, line in enumerate(lines):
        s = section_of(line)
        if s is not None:
            if start is not None:
                return start, i
            if s == section:
                start = i
    return (start, len(lines)) if start is not None else None


def get_value(lines, section, key):
    i = find_key(lines, section, key)
    if i is None:
        return None
    value, _ = split_comment(lines[i].split("=", 1)[1].rstrip("\r\n"))
    return value.strip()


def set_value(lines, section, key, value):
    eol = eol_of(lines)
    i = find_key(lines, section, key)
    if i is not None:
        line = lines[i]
        ending = line[len(line.rstrip("\r\n")):] or eol
        left, rhs = line.rstrip("\r\n").split("=", 1)
        _, comment = split_comment(rhs)
        lines[i] = f"{left}={value}{comment}{ending}"
        return
    rng = section_range(lines, section)
    if rng is not None:
        lines.insert(rng[0] + 1, f"{key}={value}{eol}")
        return
    if lines and not lines[-1].endswith(("\n", "\r")):
        lines[-1] += eol
    lines.extend([eol, f"[{section}]{eol}", f"{key}={value}{eol}"])


def delete_key(lines, section, key):
    i = find_key(lines, section, key)
    if i is not None:
        del lines[i]


def copy_section(dst_lines, src_lines, section):
    """Make dst's [SECTION] identical to src's (removed if src has none)."""
    src = section_range(src_lines, section)
    dst = section_range(dst_lines, section)
    if src is None:
        if dst is not None:
            del dst_lines[dst[0]:dst[1]]
        return
    block = src_lines[src[0]:src[1]]
    if block and not block[-1].endswith(("\n", "\r")):
        block[-1] += eol_of(dst_lines)
    if dst is None:
        if dst_lines and not dst_lines[-1].endswith(("\n", "\r")):
            dst_lines[-1] += eol_of(dst_lines)
        dst_lines.extend(block)
    else:
        dst_lines[dst[0]:dst[1]] = block


# --- lookup-table references (power.lut, final.rto ...) ----------------------
LUT_EXT = (".lut", ".rto")
REF_RE = re.compile(r"[^\s=,;|\"'/\\()]+\.(?:lut|rto)(?![A-Za-z0-9_])", re.I)


def is_lut(name):
    return name.lower().endswith(LUT_EXT)


def lut_refs(lines):
    out = set()
    for line in lines:
        if "=" not in line or section_of(line) is not None:
            continue
        value, _ = split_comment(line.split("=", 1)[1].rstrip("\r\n"))
        out.update(m.group(0).lower() for m in REF_RE.finditer(value))
    return out


def rename_refs(lines, mapping):
    if not mapping:
        return lines
    out = []
    for line in lines:
        if "=" in line and section_of(line) is None:
            left, rhs = line.split("=", 1)
            body = rhs.rstrip("\r\n")
            ending = rhs[len(body):]
            value, comment = split_comment(body)
            value = REF_RE.sub(lambda m: mapping.get(m.group(0).lower(), m.group(0)), value)
            line = f"{left}={value}{comment}{ending}"
        out.append(line)
    return out


# =============================================================================
# data.acd reading (same method as Content Manager / AcTools)
# =============================================================================
class SwapError(Exception):
    pass


def _tdiv(a, b):
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b > 0) else -q


def acd_key(folder):
    c = [ord(ch) & 0xFF for ch in folder]
    n = len(c)
    m64 = (1 << 64) - 1
    p1 = sum(c)
    p2, i = 0, 0
    while i < n - 1:
        p2 = (p2 * c[i] - c[i + 1]) & m64
        i += 2
    p3, i = 0, 1
    while i < n - 3:
        p3 *= c[i]
        p3 = _tdiv(p3, ((c[i + 1] + 0x1B) & 0xFF) or 1)
        p3 += -0x1B - c[i - 1]
        i += 3
    p4 = 0x1683
    for i in range(1, n):
        p4 -= c[i]
    p5, i = 0x42, 1
    while i < n - 4:
        t = ((c[i] + 0xF) & 0xFF) * p5
        p5 = ((c[i - 1] + 0xF) * t + 0x16) & m64
        i += 4
    p6, i = 0x65, 0
    while i < n - 2:
        p6 -= c[i]
        i += 2
    p7, i = 0xAB, 0
    while i < n - 2:
        p7 %= c[i]
        i += 2
    p8 = 0xAB
    for i in range(n - 1):
        p8 = p8 // c[i] + c[i + 1]
    return "-".join(str(p & 0xFF) for p in (p1, p2, p3, p4, p5, p6, p7, p8))


def _acd_entries(raw):
    pos, size = 0, len(raw)
    if size >= 8 and struct.unpack_from("<i", raw, 0)[0] == -1111:
        pos = 8
    out = []
    while pos + 4 <= size:
        nlen = struct.unpack_from("<i", raw, pos)[0]
        pos += 4
        if nlen <= 0 or nlen > 512 or pos + nlen + 4 > size:
            raise SwapError("bad acd")
        name = raw[pos:pos + nlen].decode("latin-1")
        pos += nlen
        dlen = struct.unpack_from("<i", raw, pos)[0]
        pos += 4
        if dlen < 0 or pos + dlen * 4 > size:
            raise SwapError("bad acd")
        out.append((name, raw[pos:pos + dlen * 4]))
        pos += dlen * 4
    return out


def _acd_decrypt(block, key):
    k = key.encode("latin-1")
    L = len(k)
    low = block[0::4]
    return bytes((v - k[i % L]) & 0xFF for i, v in enumerate(low))


def _looks_like_text(b):
    if not b:
        return True
    sample = b[:2000]
    good = sum(1 for ch in sample if ch in (9, 10, 13) or 32 <= ch < 127)
    return good / len(sample) > 0.9


def read_acd(path, folder):
    with open(path, "rb") as f:
        raw = f.read()
    try:
        entries = _acd_entries(raw)
    except (SwapError, struct.error):
        raise SwapError(f"Could not read the data.acd of '{folder}': the file is damaged "
                        "or not an Assetto Corsa archive.")
    test = next((e for e in entries if e[0].lower() == "car.ini"), entries[0] if entries else None)
    for candidate in dict.fromkeys([folder, folder.lower()]):
        key = acd_key(candidate)
        if test is None or _looks_like_text(_acd_decrypt(test[1], key)):
            return {name: _acd_decrypt(block, key) for name, block in entries}
    raise SwapError(
        f"Could not decrypt the data.acd of '{folder}'. The key depends on the car's folder "
        "name, so the folder may have been renamed (or the car uses extra protection).\n\n"
        "Unpack it in Content Manager instead: open the car, then 'Unpack data' (Ctrl+J).")


# =============================================================================
# Car discovery / reading
# =============================================================================
def cars_dir(ac_root):
    return os.path.join(ac_root, "content", "cars")


def ui_json_path(car_path):
    return os.path.join(car_path, "ui", "ui_car.json")


def car_display_name(car_path, folder):
    try:
        with open(ui_json_path(car_path), "r", encoding="utf-8-sig", errors="replace") as f:
            m = re.search(r'"name"\s*:\s*"((?:[^"\\]|\\.)*)"', f.read())
            if m and m.group(1).strip():
                try:
                    return json.loads('"' + m.group(1) + '"').strip()
                except ValueError:
                    return m.group(1).strip()
    except OSError:
        pass
    return folder


def find_cars(ac_root):
    base = cars_dir(ac_root)
    out = []
    if not os.path.isdir(base):
        return out
    for folder in sorted(os.listdir(base), key=str.lower):
        p = os.path.join(base, folder)
        if not os.path.isdir(p):
            continue
        ui = load_ui(p) or {}
        name = str(ui.get("name") or "").strip() or car_display_name(p, folder)
        tags = ui.get("tags") if isinstance(ui.get("tags"), list) else []
        out.append({
            "folder": folder,
            "name": name,
            "brand": str(ui.get("brand") or "").strip(),
            "cls": str(ui.get("class") or "").strip(),
            "tags": [str(t).strip().lower() for t in tags if str(t).strip() and not str(t).startswith("#")],
            "has_data": os.path.isdir(os.path.join(p, "data")),
            "has_acd": os.path.isfile(os.path.join(p, "data.acd")),
        })
    return out


def car_preview_image(ac_root, folder):
    skins = os.path.join(cars_dir(ac_root), folder, "skins")
    try:
        for s in sorted(os.listdir(skins)):
            for n in ("preview.jpg", "preview.png"):
                pth = os.path.join(skins, s, n)
                if os.path.isfile(pth):
                    return pth
    except OSError:
        pass
    return None


def car_badge(ac_root, folder):
    pth = os.path.join(cars_dir(ac_root), folder, "ui", "badge.png")
    return pth if os.path.isfile(pth) else None


def guess_ac_root():
    candidates = [
        r"C:\Program Files (x86)\Steam\steamapps\common\assettocorsa",
        r"C:\Program Files\Steam\steamapps\common\assettocorsa",
    ]
    for d in "CDEFGH":
        candidates += [
            rf"{d}:\SteamLibrary\steamapps\common\assettocorsa",
            rf"{d}:\Steam\steamapps\common\assettocorsa",
            rf"{d}:\Games\Steam\steamapps\common\assettocorsa",
        ]
    for c in candidates:
        if os.path.isdir(os.path.join(c, "content", "cars")):
            return c
    return ""


def read_files(folder):
    """{lowercase name: (real name, bytes)} for the top-level files of a folder."""
    out = {}
    for f in os.listdir(folder):
        p = os.path.join(folder, f)
        if os.path.isfile(p):
            with open(p, "rb") as fh:
                out[f.lower()] = (f, fh.read())
    return out


def check_complete(car, files):
    """Stop before building a broken car from half-empty physics files."""
    missing = []
    car_ini = to_lines(files["car.ini"][1]) if "car.ini" in files else None
    sus_ini = to_lines(files["suspensions.ini"][1]) if "suspensions.ini" in files else None
    if car_ini is None:
        missing.append("car.ini")
    elif section_range(car_ini, "BASIC") is None:
        missing.append("[BASIC] in car.ini")
    elif get_value(car_ini, "BASIC", "TOTALMASS") is None:
        missing.append("TOTALMASS in car.ini")
    if sus_ini is None:
        missing.append("suspensions.ini")
    elif get_value(sus_ini, "BASIC", "WHEELBASE") is None:
        missing.append("WHEELBASE in suspensions.ini")
    if missing:
        raise SwapError(tr("m.incomplete", car, ", ".join(missing)))


def read_car_data(ac_root, car, log):
    """Returns (files, subdirs, packed). Never changes the car.

    Like the game, a data.acd wins over a data folder: some cars ship a stripped
    "decoy" data folder next to their real data.acd.
    """
    car_dir = os.path.join(cars_dir(ac_root), car)
    data = os.path.join(car_dir, "data")
    acd = os.path.join(car_dir, "data.acd")
    if os.path.isfile(acd):
        try:
            raw = read_acd(acd, car)
        except SwapError:
            if not os.path.isdir(data):
                raise
            log(tr("log.acd_fallback", car))
        else:
            if os.path.isdir(data):
                log(tr("log.acd_preferred", car))
            log(tr("log.unpacked", car, len(raw)))
            files = {n.lower(): (n, b) for n, b in raw.items()}
            check_complete(car, files)
            return files, [], True
    if os.path.isdir(data):
        subdirs = [os.path.join(data, d) for d in os.listdir(data)
                   if os.path.isdir(os.path.join(data, d))]
        files = read_files(data)
        check_complete(car, files)
        return files, subdirs, False
    raise SwapError(f"'{car}': there is neither a data folder nor a data.acd file.")


def write_files(files, folder, subdirs=()):
    os.makedirs(folder, exist_ok=True)
    for name, data in files.values():
        with open(os.path.join(folder, name), "wb") as f:
            f.write(data)
    for sd in subdirs:
        dst = os.path.join(folder, os.path.basename(sd))
        if not os.path.exists(dst):
            shutil.copytree(sd, dst)


# =============================================================================
# The core: build car 2's new data from car 1 + car 2
# =============================================================================
def build_data(donor, body, take, log):
    donor = dict(donor)

    # 1. donor .lut/.rto files whose name clashes with a different body file get renamed
    taken_names = set(donor) | set(body)
    mapping = {}
    for low, (name, data) in list(donor.items()):
        if is_lut(low) and low in body and body[low][1] != data:
            stem, ext = os.path.splitext(name)
            n = 1
            new = f"{stem}_swap{ext}"
            while new.lower() in taken_names:
                n += 1
                new = f"{stem}_swap{n}{ext}"
            taken_names.add(new.lower())
            mapping[low] = new
    if mapping:
        for low, (name, data) in list(donor.items()):
            if not is_lut(low):
                donor[low] = (name, from_lines(rename_refs(to_lines(data), mapping)))
        for low, new in mapping.items():
            donor[new.lower()] = (new, donor.pop(low)[1])

    out = {}
    # 2. every ini / other file, resolved by owner
    for low in sorted(set(donor) | set(body)):
        if is_lut(low):
            continue
        owner = file_owner(low)
        from_donor = take(owner)
        src = donor if from_donor else body
        if low not in src:
            if from_donor and low in NEVER_REMOVE and low in body:
                src, from_donor = body, False
            else:
                continue
        name, data = src[low]
        rules_s = SECTION_RULES.get(low, [])
        rules_k = KEY_RULES.get(low, [])
        if rules_s or rules_k:
            lines = to_lines(data)
            for sec, grp in rules_s:
                want = take(grp)
                if want == from_donor:
                    continue
                other = donor if want else body
                if low in other:
                    copy_section(lines, to_lines(other[low][1]), sec)
            for sec, key, grp in rules_k:
                want = take(grp)
                if want == from_donor:
                    continue
                other = donor if want else body
                if low not in other:
                    continue
                v = get_value(to_lines(other[low][1]), sec, key)
                before = get_value(lines, sec, key)
                if v is None:
                    delete_key(lines, sec, key)
                else:
                    set_value(lines, sec, key, v)
                if grp in LOUD_GROUPS and not (v is None and before is None):
                    log(f"  {name} [{sec}] {key}: {before} -> {v}")
            data = from_lines(lines)
        out[low] = (name, data)

    # 3. lookup tables the final files point at
    refs = set()
    for low, (name, data) in out.items():
        if low.endswith(".ini"):
            refs |= lut_refs(to_lines(data))
    renamed = {v.lower() for v in mapping.values()}
    for r in refs:
        if r in renamed and r in donor:
            out[r] = donor[r]
        elif r in body:
            out[r] = body[r]
        elif r in donor:
            out[r] = donor[r]
    # unreferenced tables: keep car 2's; add car 1's when "everything else" is taken
    for low, v in body.items():
        if is_lut(low) and low not in out:
            out[low] = v
    if take("other"):
        for low, v in donor.items():
            if is_lut(low) and low not in out:
                out[low] = v
    return out


# =============================================================================
# Sound (sfx folder: <car>.bank + GUIDs.txt)
# =============================================================================
def global_guids(ac_root):
    p = os.path.join(ac_root, "content", "sfx", "GUIDs.txt")
    try:
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()
    except OSError:
        return []


def _guid_line_re(car_id):
    e = re.escape(car_id)
    return re.compile(rf"(?i)(event:/cars/{e}/|bank:/{e}(\s|$))")


def get_sound(ac_root, car_dir, car_id):
    sfx = os.path.join(car_dir, "sfx")
    banks = {}
    if os.path.isdir(sfx):
        for f in os.listdir(sfx):
            if f.lower().endswith(".bank"):
                with open(os.path.join(sfx, f), "rb") as fh:
                    banks[f] = fh.read()
    guids, official = None, False
    gp = os.path.join(sfx, "GUIDs.txt")
    if os.path.isfile(gp):
        with open(gp, "r", encoding="utf-8", errors="replace") as f:
            guids = f.read().splitlines()
    else:
        rx = _guid_line_re(car_id)
        guids = [l for l in global_guids(ac_root) if rx.search(l)]
        official = bool(guids)
    if not banks or not guids:
        return None
    return {"id": car_id, "banks": banks, "guids": guids, "official": official}


def install_sound(ac_root, snd, target_dir, target_id, backup_ts, log):
    sfx = os.path.join(target_dir, "sfx")
    if os.path.isdir(sfx):
        if backup_ts:
            shutil.copytree(sfx, os.path.join(target_dir, f"sfx_backup_{backup_ts}"))
        shutil.rmtree(sfx)
    os.makedirs(sfx)
    src = snd["id"]
    for name, data in snd["banks"].items():
        new = target_id + name[len(src):] if name.lower().startswith(src.lower()) else name
        with open(os.path.join(sfx, new), "wb") as f:
            f.write(data)
    e = re.escape(src)
    lines = []
    for l in snd["guids"]:
        l = re.sub(rf"(?i)(event:/cars/){e}(?=/)", lambda m: m.group(1) + target_id, l)
        l = re.sub(rf"(?i)(bank:/){e}", lambda m: m.group(1) + target_id, l)
        lines.append(l)
    with open(os.path.join(sfx, "GUIDs.txt"), "w", encoding="utf-8", newline="") as f:
        f.write("\r\n".join(lines) + "\r\n")
    if any(_guid_line_re(target_id).search(l) for l in global_guids(ac_root)):
        log(tr("log.sound_official", target_id))


# =============================================================================
# Renaming / cloning
# =============================================================================
def rename_car(car_dir, new_name, log):
    ci = os.path.join(car_dir, "data", "car.ini")
    if os.path.isfile(ci):
        with open(ci, "rb") as f:
            lines = to_lines(f.read())
        set_value(lines, "INFO", "SCREEN_NAME", new_name)
        with open(ci, "wb") as f:
            f.write(from_lines(lines))
    uj = ui_json_path(car_dir)
    if os.path.isfile(uj):
        with open(uj, "r", encoding="utf-8-sig", errors="replace") as f:
            text = f.read()
        esc = json.dumps(new_name, ensure_ascii=False)
        text, n = re.subn(r'"name"\s*:\s*"(?:[^"\\]|\\.)*"', lambda m: '"name": ' + esc, text, count=1)
        if n:
            with open(uj, "w", encoding="utf-8") as f:
                f.write(text)
    log(tr("log.rename", new_name))


def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    return s[:60]


def unique_folder(base, wanted):
    cand, n = wanted, 2
    while os.path.exists(os.path.join(base, cand)):
        cand = f"{wanted}_{n}"
        n += 1
    return cand


CLONE_SKIP = ("data_backup_*", "sfx_backup_*", "data.acd*", "_physics_swap_tmp_*",
              "physics_swap_log.txt")


def _clone_ignore(dir_, names):
    return [n for n in names if any(fnmatch.fnmatch(n.lower(), p) for p in CLONE_SKIP)]


# =============================================================================
# High level operations
# =============================================================================
def _stamp():
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")


def _write_into_car(ac_root, car, out, bsub, packed, bfiles, ts, log):
    """Back up car's data, write `out` as its new data folder, rename data.acd."""
    car_dir = os.path.join(cars_dir(ac_root), car)
    data = os.path.join(car_dir, "data")
    backup = os.path.join(car_dir, f"data_backup_{ts}")
    if os.path.isdir(data):
        shutil.copytree(data, backup)
    else:
        write_files(bfiles, backup)
        open(os.path.join(backup, "_from_acd.txt"), "w").close()
    uj = ui_json_path(car_dir)
    if os.path.isfile(uj):
        shutil.copy2(uj, os.path.join(backup, "_ui_car.json"))
    log(tr("log.backup", car, os.path.basename(backup)))
    staging = os.path.join(car_dir, f"_physics_swap_tmp_{ts}")
    try:
        write_files(out, staging, bsub)
        if os.path.isdir(data):
            shutil.rmtree(data)
        os.rename(staging, data)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        if not os.path.isdir(data) and not packed:
            shutil.copytree(backup, data)
        raise
    acd = os.path.join(car_dir, "data.acd")
    if os.path.isfile(acd):
        os.rename(acd, os.path.join(car_dir, f"data.acd.backup_{ts}"))
        log(tr("log.acd"))
    return backup


def _note(car_dir, text):
    try:
        with open(os.path.join(car_dir, "physics_swap_log.txt"), "a", encoding="utf-8") as f:
            f.write(f"{_stamp()}: {text}\n")
    except OSError:
        pass


def swap_physics(ac_root, donor, body, groups, keeps, clone_name="", new_name="", log=print,
                 update_stats=True, setups_dir=None):
    groups = [g for g in PHYSICS_GROUPS if g in set(groups)]
    if donor == body:
        raise SwapError(tr("m.same_car"))
    if not groups:
        raise SwapError(tr("m.no_groups"))
    base = cars_dir(ac_root)
    ts = _stamp()
    log(tr("log.head", donor, body))
    log(tr("log.groups", ", ".join(groups)))

    dfiles, dsub, _ = read_car_data(ac_root, donor, log)
    bfiles, bsub, bpacked = read_car_data(ac_root, body, log)
    take = make_take(groups, keeps)
    out = build_data(dfiles, bfiles, take, log)
    if "tyres" in groups and keeps.get("tyresize", True):
        fit_tyre_size(out, bfiles, log)
    if take("other"):
        names = {os.path.basename(s).lower() for s in bsub}
        bsub = list(bsub) + [s for s in dsub if os.path.basename(s).lower() not in names]

    donor_dir = os.path.join(base, donor)
    if clone_name:
        new_id = unique_folder(base, slugify(clone_name) or f"{body}_swap")
        target = os.path.join(base, new_id)
        shutil.copytree(os.path.join(base, body), target, ignore=_clone_ignore)
        try:
            if os.path.isdir(os.path.join(target, "data")):
                shutil.rmtree(os.path.join(target, "data"))
            write_files(out, os.path.join(target, "data"), bsub)
            snd_from = (donor_dir, donor) if "sound" in groups else (os.path.join(base, body), body)
            snd = get_sound(ac_root, *snd_from)
            if snd:
                install_sound(ac_root, snd, target, new_id, None, log)
                if "sound" in groups:
                    log(tr("log.sound", donor, new_id))
            else:
                log(tr("log.sound_none", snd_from[1]))
            rename_car(target, clone_name, log)
            if update_stats:
                update_ui_stats(target, ui_specs_of(donor_dir), groups, log)
            if setups_dir is not None:
                copy_setups(setups_dir, donor, new_id, log)
        except Exception:
            shutil.rmtree(target, ignore_errors=True)
            raise
        log(tr("log.clone", clone_name, new_id))
        _note(target, f"clone of '{body}' with physics from '{donor}' ({', '.join(groups)})")
        log(tr("log.done"))
        return new_id

    body_dir = os.path.join(base, body)
    _write_into_car(ac_root, body, out, bsub, bpacked, bfiles, ts, log)
    if "sound" in groups:
        snd = get_sound(ac_root, donor_dir, donor)
        if snd:
            install_sound(ac_root, snd, body_dir, body, ts, log)
            log(tr("log.sound", donor, body))
        else:
            log(tr("log.sound_none", donor))
    if new_name.strip():
        rename_car(body_dir, new_name.strip(), log)
    if update_stats:
        update_ui_stats(body_dir, ui_specs_of(donor_dir), groups, log)
    if setups_dir is not None:
        copy_setups(setups_dir, donor, body, log)
    what = "everything" if set(groups) == set(PHYSICS_GROUPS) else ", ".join(groups)
    _note(body_dir, f"physics from {car_display_name(donor_dir, donor)} ({what}). Backup: data_backup_{ts}")
    log(tr("log.done"))
    return body


def list_backups(ac_root, car):
    d = os.path.join(cars_dir(ac_root), car)
    if not os.path.isdir(d):
        return []
    return sorted([f for f in os.listdir(d) if f.startswith("data_backup_")
                   and os.path.isdir(os.path.join(d, f))], reverse=True)


def restore_backup(ac_root, car, backup_name, log=print):
    d = os.path.join(cars_dir(ac_root), car)
    data, backup = os.path.join(d, "data"), os.path.join(d, backup_name)
    if not os.path.isdir(backup):
        raise SwapError("Backup not found.")
    ts = backup_name[len("data_backup_"):]
    if os.path.isdir(data):
        shutil.rmtree(data)
    if not os.path.isfile(os.path.join(backup, "_from_acd.txt")):
        shutil.copytree(backup, data, ignore=lambda _d, names: [n for n in names if n in ("_ui_car.json", "_from_acd.txt")])
    ub = os.path.join(backup, "_ui_car.json")
    if os.path.isfile(ub):
        shutil.copy2(ub, ui_json_path(d))
    # a data.acd made after this backup (e.g. packed later) would hide the restored data
    cur = os.path.join(d, "data.acd")
    if os.path.isfile(cur):
        os.rename(cur, os.path.join(d, f"data.acd.old_{_stamp()}"))
    acd_bak = os.path.join(d, f"data.acd.backup_{ts}")
    if os.path.isfile(acd_bak):
        os.rename(acd_bak, cur)
    sfx_bak = os.path.join(d, f"sfx_backup_{ts}")
    if os.path.isdir(sfx_bak):
        sfx = os.path.join(d, "sfx")
        if os.path.isdir(sfx):
            shutil.rmtree(sfx)
        shutil.copytree(sfx_bak, sfx)
    log(tr("log.restored", car, backup_name))


# =============================================================================
# Engine / tyre library
# =============================================================================
LIB_GROUP = {"engines": "engine", "tyres": "tyres"}

LIB_README = """AC Physics Swap - library
=========================

engines\\   saved engines        (one folder per engine)
tyres\\     saved tyre sets      (one folder per set)

Each entry folder looks like this:

    <name>\\
        info.json        {"name": "...", "source_car": "...", "source_id": "<car folder>", "has_sound": true}
        data\\           engine: engine.ini (+ ctrl_turbo*.ini) and every .lut/.rto file they use
                         tyres:  tyres.ini and every .lut file it uses
        sfx\\            engines only, optional: <source_id>.bank and GUIDs.txt

To add one by hand: make a folder, copy the files from a car's data folder into data\\,
and (for an engine sound) the car's sfx folder into sfx\\. Set source_id in info.json to
the folder name of the car the sound came from.

When an engine with sound is applied, the bank is renamed to <target car folder>.bank and
the GUIDs.txt paths are rewritten for the target car.
Only the PHYSICS of tyres is stored - tyre 3D models and textures belong to the car's model.
"""


def app_dir():
    return os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))


_DATA_DIR = []


def data_dir():
    """Next to the app when that folder is writable (portable use), else the AC Physics Swap folder in %APPDATA%."""
    if _DATA_DIR:
        return _DATA_DIR[0]
    d = app_dir()
    try:
        probe = os.path.join(d, ".write_test")
        with open(probe, "w") as f:
            f.write("x")
        os.remove(probe)
    except OSError:
        d = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "AC Physics Swap")
        os.makedirs(d, exist_ok=True)
    _DATA_DIR.append(d)
    return d


def lib_root():
    return os.path.join(data_dir(), "AC Physics Swap Library")


def lib_dir(kind):
    root = lib_root()
    d = os.path.join(root, kind)
    os.makedirs(d, exist_ok=True)
    os.makedirs(os.path.join(root, "engines"), exist_ok=True)
    os.makedirs(os.path.join(root, "tyres"), exist_ok=True)
    readme = os.path.join(root, "README.txt")
    if not os.path.exists(readme):
        try:
            with open(readme, "w", encoding="utf-8") as f:
                f.write(LIB_README)
        except OSError:
            pass
    return d


def safe_folder_name(name):
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip().strip(".")
    return s[:80] or "entry"


def list_lib(kind):
    d = lib_dir(kind)
    out = []
    for f in sorted(os.listdir(d), key=str.lower):
        p = os.path.join(d, f)
        if not os.path.isdir(os.path.join(p, "data")):
            continue
        info = {"name": f, "source_car": "", "source_id": "", "has_sound": False}
        try:
            with open(os.path.join(p, "info.json"), "r", encoding="utf-8-sig") as fh:
                info.update(json.load(fh))
        except (OSError, ValueError):
            pass
        info["has_sound"] = bool(info.get("has_sound")) and os.path.isdir(os.path.join(p, "sfx"))
        info["folder"] = f
        out.append(info)
    return out


def lib_exists(kind, name):
    return os.path.exists(os.path.join(lib_dir(kind), safe_folder_name(name)))


def save_to_lib(kind, ac_root, car, name, with_sound, log=print):
    group = LIB_GROUP[kind]
    files, _, _ = read_car_data(ac_root, car, log)
    picked = {low: v for low, v in files.items()
              if not is_lut(low) and (file_owner(low) == group or
                                      (with_sound and group == "engine" and file_owner(low) == "sound"))}
    if not any(file_owner(l) == group for l in picked):
        raise SwapError(f"'{car}' has no {'engine.ini' if group == 'engine' else 'tyres.ini'}.")
    refs = set()
    for low, (n, data) in picked.items():
        refs |= lut_refs(to_lines(data))
    for r in refs:
        if r in files:
            picked[r] = files[r]
    dest = os.path.join(lib_dir(kind), safe_folder_name(name))
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    write_files(picked, os.path.join(dest, "data"))
    has_sound = False
    car_dir = os.path.join(cars_dir(ac_root), car)
    if with_sound and group == "engine":
        snd = get_sound(ac_root, car_dir, car)
        if snd:
            sfx = os.path.join(dest, "sfx")
            os.makedirs(sfx)
            for bn, data in snd["banks"].items():
                with open(os.path.join(sfx, bn), "wb") as f:
                    f.write(data)
            with open(os.path.join(sfx, "GUIDs.txt"), "w", encoding="utf-8", newline="") as f:
                f.write("\r\n".join(snd["guids"]) + "\r\n")
            has_sound = True
        else:
            log(tr("log.sound_none", car))
    info = {"name": name, "kind": kind, "source_car": car_display_name(car_dir, car),
            "source_id": car, "has_sound": has_sound, "ui": ui_specs_of(car_dir),
            "created": datetime.datetime.now().isoformat(timespec="seconds")}
    with open(os.path.join(dest, "info.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2, ensure_ascii=False)
    log(tr("log.lib_saved", group, name, len(picked), tr("log.with_sound") if has_sound else ""))


def apply_from_lib(kind, ac_root, car, entry, with_sound, log=print, keeps=None, update_stats=True):
    group = LIB_GROUP[kind]
    dest = os.path.join(lib_dir(kind), entry["folder"])
    log(tr("log.lib_head", group, entry.get("name", entry["folder"]), car))
    donor = read_files(os.path.join(dest, "data"))
    use_sound = with_sound and group == "engine" and entry.get("has_sound")
    groups = {group} | ({"sound"} if use_sound else set())
    bfiles, bsub, bpacked = read_car_data(ac_root, car, log)
    keeps = keeps or {}
    out = build_data(donor, bfiles, make_take(groups, keeps), log)
    if group == "tyres" and keeps.get("tyresize", True):
        fit_tyre_size(out, bfiles, log)
    ts = _stamp()
    car_dir = os.path.join(cars_dir(ac_root), car)
    _write_into_car(ac_root, car, out, bsub, bpacked, bfiles, ts, log)
    if use_sound:
        src_id = entry.get("source_id") or ""
        snd = get_sound(ac_root, dest, src_id) if src_id else None
        if snd is None and os.path.isdir(os.path.join(dest, "sfx")):
            banks = [f for f in os.listdir(os.path.join(dest, "sfx")) if f.lower().endswith(".bank")]
            if banks:
                snd = get_sound(ac_root, dest, os.path.splitext(banks[0])[0])
        if snd:
            install_sound(ac_root, snd, car_dir, car, ts, log)
            log(tr("log.sound", entry.get("name", ""), car))
        else:
            log(tr("log.sound_none", entry.get("name", "")))
    if update_stats and group == "engine" and entry.get("ui"):
        update_ui_stats(car_dir, entry["ui"], [group], log)
    _note(car_dir, f"{group} '{entry.get('name')}' from the library. Backup: data_backup_{ts}")
    log(tr("log.done"))


def delete_lib(kind, entry):
    shutil.rmtree(os.path.join(lib_dir(kind), entry["folder"]))


# =============================================================================
# Settings
# =============================================================================
def config_path():
    return os.path.join(data_dir(), "ac_physics_swap_settings.json")


def load_config():
    try:
        with open(config_path(), "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_config(cfg):
    try:
        with open(config_path(), "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except OSError:
        pass


# =============================================================================
# Tyre size fit (keeps wheels from floating / sinking after a swap)
# =============================================================================
TYRE_SEC_RE = re.compile(r"^(FRONT|REAR)(_\d+)?$")
TYRE_SIZE_KEYS = ("RADIUS", "RIM_RADIUS")


def tyre_sections(lines):
    return [s for s in (section_of(l) for l in lines) if s and TYRE_SEC_RE.match(s)]


def fit_tyre_size(out, body, log):
    """Give every compound in out's tyres.ini car 2's RADIUS / RIM_RADIUS."""
    if "tyres.ini" not in out or "tyres.ini" not in body:
        return
    name, data = out["tyres.ini"]
    lines = to_lines(data)
    blines = to_lines(body["tyres.ini"][1])
    changed = False
    for sec in tyre_sections(lines):
        axle = sec.split("_")[0]
        for key in TYRE_SIZE_KEYS:
            v = get_value(blines, axle, key)
            before = get_value(lines, sec, key)
            if v is not None and before is not None and v != before:
                set_value(lines, sec, key, v)
                changed = True
                if sec == axle:
                    log(f"  tyres.ini [{sec}] {key}: {before} -> {v}")
    if changed:
        out["tyres.ini"] = (name, from_lines(lines))


# =============================================================================
# Car stats (for the preview and the tuning page)
# =============================================================================
def _num(v):
    try:
        return float(str(v).split(",")[0])
    except (TypeError, ValueError):
        return None


def read_lut(files, ref):
    if not ref or ref.lower() not in files:
        return []
    pts = []
    for line in files[ref.lower()][1].decode("latin-1").splitlines():
        line = split_comment(line)[0]
        if "|" in line:
            a, b = line.split("|", 1)
            try:
                pts.append((float(a), float(b)))
            except ValueError:
                pass
    return pts


def car_stats(files):
    def lines(n):
        return to_lines(files[n][1]) if n in files else []
    car, eng, drv = lines("car.ini"), lines("engine.ini"), lines("drivetrain.ini")
    sus, tyr, brk = lines("suspensions.ini"), lines("tyres.ini"), lines("brakes.ini")
    st = {}
    lut = read_lut(files, get_value(eng, "HEADER", "POWER_CURVE"))
    if lut:
        boost = 0.0
        for i in range(4):
            b = _num(get_value(eng, f"TURBO_{i}", "MAX_BOOST"))
            if b:
                boost += b
        st["torque"] = max(t for _, t in lut) * (1 + boost)
        st["power"] = max(r * t for r, t in lut) * (1 + boost) / 7127.0
    st["weight"] = _num(get_value(car, "BASIC", "TOTALMASS"))
    st["limiter"] = _num(get_value(eng, "ENGINE_DATA", "LIMITER"))
    st["drive"] = get_value(drv, "TRACTION", "TYPE")
    st["gears"] = _num(get_value(drv, "GEARS", "COUNT"))
    st["wheelbase"] = _num(get_value(sus, "BASIC", "WHEELBASE"))
    st["track"] = _num(get_value(sus, "FRONT", "TRACK"))
    st["tyre"] = get_value(tyr, "FRONT", "NAME")
    st["tyre_radius"] = _num(get_value(tyr, "FRONT", "RADIUS"))
    st["grip"] = _num(get_value(tyr, "FRONT", "DY_REF"))
    st["brakes"] = _num(get_value(brk, "DATA", "MAX_TORQUE"))
    st["steer_lock"] = _num(get_value(car, "CONTROLS", "STEER_LOCK"))
    st["fuel"] = _num(get_value(car, "FUEL", "MAX_FUEL"))
    return {k: v for k, v in st.items() if v is not None}


def fmt_stat(key, v):
    if v is None:
        return "-"
    if key == "power":
        return f"~{v:.0f} hp"
    if key == "torque":
        return f"~{v:.0f} Nm"
    if key == "weight":
        return f"{v:.0f} kg"
    if key == "limiter":
        return f"{v:.0f} rpm"
    if key in ("wheelbase", "track"):
        return f"{v * 1000:.0f} mm"
    if key == "tyre_radius":
        return f"{v * 1000:.0f} mm"
    if key == "gears":
        return f"{v:.0f}"
    if key == "steer_lock":
        return f"{v:.0f}°"
    if key == "fuel":
        return f"{v:.0f} L"
    if key == "grip":
        return f"{v:.3f}"
    if key == "brakes":
        return f"{v:.0f} Nm"
    return str(v)


STAT_ORDER = ["power", "torque", "weight", "drive", "gears", "limiter", "tyre", "tyre_radius",
              "wheelbase", "track", "steer_lock", "fuel"]


def preview_swap(ac_root, donor, body, groups, keeps, log=lambda m: None):
    dfiles, _, _ = read_car_data(ac_root, donor, log)
    bfiles, _, _ = read_car_data(ac_root, body, log)
    out = build_data(dfiles, bfiles, make_take(groups, keeps), lambda m: None)
    if "tyres" in groups and keeps.get("tyresize", True):
        fit_tyre_size(out, bfiles, lambda m: None)
    before, after, ref = car_stats(bfiles), car_stats(out), car_stats(dfiles)
    warn = []
    if "tyres" in groups:
        rb, rd = before.get("tyre_radius"), ref.get("tyre_radius")
        if rb and rd and abs(rd - rb) >= 0.005:
            warn.append(("tyre_kept" if keeps.get("tyresize", True) else "tyre_diff",
                         abs(rd - rb) * 1000, "bigger" if rd > rb else "smaller"))
    tb, tr_ = before.get("track"), after.get("track")
    if tb and tr_ and tr_ - tb >= 0.02:
        warn.append(("track_diff", (tr_ - tb) * 1000, ""))
    return before, after, ref, warn


# =============================================================================
# Content Manager stats (ui_car.json specs)
# =============================================================================
SPEC_KEYS_ENGINE = ("bhp", "torque")
SPEC_KEYS_ALL = ("bhp", "torque", "weight", "topspeed", "acceleration", "pwratio", "range")


def load_ui(car_dir):
    p = ui_json_path(car_dir)
    try:
        with open(p, "r", encoding="utf-8-sig", errors="replace") as f:
            text = f.read()
    except OSError:
        return None
    try:
        return json.loads(text)
    except ValueError:
        try:  # CM files sometimes have trailing commas
            return json.loads(re.sub(r",\s*([}\]])", r"\1", text))
        except ValueError:
            return None


def save_ui(car_dir, data):
    with open(ui_json_path(car_dir), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def ui_specs_of(car_dir):
    ui = load_ui(car_dir) or {}
    return {"specs": ui.get("specs") or {}, "powerCurve": ui.get("powerCurve"),
            "torqueCurve": ui.get("torqueCurve")}


def update_ui_stats(target_dir, src, groups, log):
    """src = ui_specs_of(donor) style dict."""
    ui = load_ui(target_dir)
    if ui is None or not src:
        return
    specs = dict(ui.get("specs") or {})
    sspecs = src.get("specs") or {}
    allg = set(groups) >= set(PHYSICS_GROUPS)
    keys = set()
    if allg:
        keys |= set(SPEC_KEYS_ALL)
    if "engine" in groups:
        keys |= set(SPEC_KEYS_ENGINE)
    if "mass" in groups:
        keys.add("weight")
    if "engine" in groups and "mass" in groups:
        keys.add("pwratio")
    changed = [k for k in keys if k in sspecs]
    for k in changed:
        specs[k] = sspecs[k]
    ui["specs"] = specs
    if "engine" in groups:
        for k in ("powerCurve", "torqueCurve"):
            if src.get(k):
                ui[k] = src[k]
    if changed:
        save_ui(target_dir, ui)
        log(tr("log.stats", ", ".join(sorted(changed))))


# =============================================================================
# Saved setups (Documents\Assetto Corsa\setups\<car>\<track>\*.ini)
# =============================================================================
def setups_root(cfg_value=""):
    if cfg_value and os.path.isdir(cfg_value):
        return cfg_value
    home = os.path.expanduser("~")
    for docs in (os.path.join(home, "Documents"), os.path.join(home, "OneDrive", "Documents"),
                 os.path.join(home, "OneDrive", "Документы")):
        p = os.path.join(docs, "Assetto Corsa", "setups")
        if os.path.isdir(p):
            return p
    return ""


def copy_setups(root, src_id, dst_id, log):
    src = os.path.join(root, src_id) if root else ""
    if not src or not os.path.isdir(src):
        log(tr("log.setups_none", src_id))
        return 0
    n = 0
    for dirpath, _, files in os.walk(src):
        rel = os.path.relpath(dirpath, src)
        dst = os.path.join(root, dst_id, rel)
        for f in files:
            if not f.lower().endswith((".ini", ".sp")):
                continue
            target = os.path.join(dst, f)
            if os.path.exists(target):
                continue
            os.makedirs(dst, exist_ok=True)
            shutil.copy2(os.path.join(dirpath, f), target)
            n += 1
    log(tr("log.setups", n, src_id))
    return n


# =============================================================================
# Quick tuning
# =============================================================================
def _fmt(x, like):
    dec = len(like.split(".")[1]) if "." in like else 0
    dec = max(dec, 1) if abs(x) < 10 else dec
    return f"{x:.{dec}f}"


def tune_values(ac_root, car, log=lambda m: None):
    files, _, _ = read_car_data(ac_root, car, log)
    return car_stats(files)


def tune_car(ac_root, car, power_pct=0, weight=None, grip_pct=0, brake_pct=0, steer_lock=None,
             update_stats=True, log=print):
    files, sub, packed = read_car_data(ac_root, car, log)
    out = dict(files)
    done = []

    def edit(name, fn):
        if name in out:
            n, data = out[name]
            lines = to_lines(data)
            fn(lines)
            out[name] = (n, from_lines(lines))

    if power_pct:
        ref = get_value(to_lines(out["engine.ini"][1]), "HEADER", "POWER_CURVE") if "engine.ini" in out else None
        if ref and ref.lower() in out:
            n, data = out[ref.lower()]
            new = []
            for line in data.decode("latin-1").splitlines(keepends=True):
                body = line.rstrip("\r\n")
                val, comment = split_comment(body)
                if "|" in val:
                    a, b = val.split("|", 1)
                    try:
                        b2 = _fmt(float(b) * (1 + power_pct / 100), b.strip())
                        line = f"{a}|{b2}{comment}{line[len(body):]}"
                    except ValueError:
                        pass
                new.append(line)
            out[ref.lower()] = (n, "".join(new).encode("latin-1"))
            done.append(f"power {power_pct:+d}%")
    if weight:
        edit("car.ini", lambda L: set_value(L, "BASIC", "TOTALMASS", f"{weight:.0f}"))
        done.append(f"weight {weight:.0f} kg")
    if grip_pct:
        def g(L):
            for sec in tyre_sections(L):
                for k in ("DX_REF", "DY_REF"):
                    v = get_value(L, sec, k)
                    if v is not None and _num(v) is not None:
                        set_value(L, sec, k, _fmt(_num(v) * (1 + grip_pct / 100), v))
        edit("tyres.ini", g)
        done.append(f"grip {grip_pct:+d}%")
    if brake_pct:
        def b(L):
            v = get_value(L, "DATA", "MAX_TORQUE")
            if v is not None and _num(v) is not None:
                set_value(L, "DATA", "MAX_TORQUE", _fmt(_num(v) * (1 + brake_pct / 100), v))
        edit("brakes.ini", b)
        done.append(f"brakes {brake_pct:+d}%")
    if steer_lock:
        edit("car.ini", lambda L: set_value(L, "CONTROLS", "STEER_LOCK", f"{steer_lock:.0f}"))
        done.append(f"steering lock {steer_lock:.0f}°")
    if not done:
        raise SwapError(tr("m.tune_nothing"))
    ts = _stamp()
    car_dir = os.path.join(cars_dir(ac_root), car)
    _write_into_car(ac_root, car, out, sub, packed, files, ts, log)
    if update_stats:
        ui = load_ui(car_dir)
        if ui is not None:
            specs = dict(ui.get("specs") or {})
            new = car_stats(out)
            if power_pct and "power" in new:
                specs["bhp"] = f"{new['power']:.0f}bhp"
                specs["torque"] = f"{new['torque']:.0f}Nm"
            if weight:
                specs["weight"] = f"{weight:.0f}kg"
            ui["specs"] = specs
            save_ui(car_dir, ui)
    _note(car_dir, f"tuned: {', '.join(done)}. Backup: data_backup_{ts}")
    log(tr("log.tuned", ", ".join(done)))
    log(tr("log.done"))


# =============================================================================
# Pack the data folder back into data.acd
# =============================================================================
def _acd_encrypt(data, key):
    k = key.encode("latin-1")
    L = len(k)
    return b"".join(struct.pack("<i", (b + k[i % L]) & 0xFF) for i, b in enumerate(data))


def pack_acd(ac_root, car, log=print):
    car_dir = os.path.join(cars_dir(ac_root), car)
    data = os.path.join(car_dir, "data")
    if not os.path.isdir(data):
        raise SwapError(tr("m.pack_nodata"))
    files = read_files(data)
    key = acd_key(car)
    blob = bytearray()
    for low in sorted(files):
        name, content = files[low]
        nb = name.encode("latin-1")
        blob += struct.pack("<i", len(nb)) + nb + struct.pack("<i", len(content)) + _acd_encrypt(content, key)
    tmp = os.path.join(car_dir, "data.acd.new")
    with open(tmp, "wb") as f:
        f.write(blob)
    check = read_acd(tmp, car)
    if {n.lower(): b for n, b in check.items()} != {k: v[1] for k, v in files.items()}:
        os.remove(tmp)
        raise SwapError("Packing check failed - nothing was changed.")
    acd = os.path.join(car_dir, "data.acd")
    if os.path.isfile(acd):
        os.rename(acd, os.path.join(car_dir, f"data.acd.old_{_stamp()}"))
    os.rename(tmp, acd)
    log(tr("log.packed", car, len(files)))


# =============================================================================
# Backup tools
# =============================================================================
def folder_size(p):
    total = 0
    for dp, _, fs in os.walk(p):
        for f in fs:
            try:
                total += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return total


def backup_size(ac_root, car, backup_name):
    d = os.path.join(cars_dir(ac_root), car)
    ts = backup_name[len("data_backup_"):]
    size = folder_size(os.path.join(d, backup_name))
    sfx = os.path.join(d, f"sfx_backup_{ts}")
    if os.path.isdir(sfx):
        size += folder_size(sfx)
    return size


def nice_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit in ("B", "KB") else f"{n:.1f} {unit}"
        n /= 1024


def restore_original(ac_root, car, log=print):
    """Put the car back to how it was before the very first change."""
    d = os.path.join(cars_dir(ac_root), car)
    backups = list_backups(ac_root, car)
    if not backups:
        raise SwapError(tr("m.no_original"))
    oldest = backups[-1]
    restore_backup(ac_root, car, oldest, log)
    # earliest sound + data.acd backups too
    sfx = sorted(f for f in os.listdir(d) if f.startswith("sfx_backup_"))
    if sfx:
        target = os.path.join(d, "sfx")
        if os.path.isdir(target):
            shutil.rmtree(target)
        shutil.copytree(os.path.join(d, sfx[0]), target)
    acds = sorted(f for f in os.listdir(d) if f.startswith("data.acd.backup_"))
    if acds and not os.path.exists(os.path.join(d, "data.acd")):
        os.rename(os.path.join(d, acds[0]), os.path.join(d, "data.acd"))
        if os.path.isdir(os.path.join(d, "data")) and os.path.isfile(os.path.join(d, oldest, "_from_acd.txt")):
            shutil.rmtree(os.path.join(d, "data"))


def cleanup_backups(ac_root, cars, keep_newest=3, keep_original=True, log=print):
    freed, removed = 0, 0
    for c in cars:
        bks = list_backups(ac_root, c)          # newest first
        doomed = bks[keep_newest:]
        if keep_original and doomed:
            doomed = doomed[:-1]                # never the oldest
        for b in doomed:
            freed += backup_size(ac_root, c, b)
            delete_backup(ac_root, c, b)
            removed += 1
    log(tr("log.cleanup", removed, nice_size(freed)))
    return removed, freed


# =============================================================================
# Backup listing helpers (for the Backups page)
# =============================================================================
NOTE_RE = re.compile(r"^(\d{8}_\d{6}): (.*?)\. Backup: (data_backup_\d{8}_\d{6})\s*$")


def backup_notes(ac_root, car):
    notes = {}
    p = os.path.join(cars_dir(ac_root), car, "physics_swap_log.txt")
    try:
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                m = NOTE_RE.match(line.strip())
                if m:
                    notes[m.group(3)] = m.group(2)
    except OSError:
        pass
    return notes


def cars_with_backups(ac_root, cars):
    out = []
    for c in cars:
        n = len(list_backups(ac_root, c["folder"]))
        if n:
            out.append((c, n))
    return out


def delete_backup(ac_root, car, backup_name):
    d = os.path.join(cars_dir(ac_root), car)
    ts = backup_name[len("data_backup_"):]
    shutil.rmtree(os.path.join(d, backup_name))
    sfx = os.path.join(d, f"sfx_backup_{ts}")
    if os.path.isdir(sfx):
        shutil.rmtree(sfx)



# =============================================================================
# Factory reset / remove swapped files (4.4)
# =============================================================================
SWAP_MARKERS = ("data_backup_", "data.acd.backup_", "data.acd.old_", "sfx_backup_", "_physics_swap_tmp_")


def car_is_swapped(car_dir):
    """True when this app has ever changed the car (anything it leaves behind is there)."""
    try:
        names = os.listdir(car_dir)
    except OSError:
        return False
    return "physics_swap_log.txt" in names or any(n.startswith(SWAP_MARKERS) for n in names)


def swapped_cars(ac_root, cars):
    """[(car, number of backups, has original data.acd)] for every car the app has changed."""
    out = []
    for c in cars:
        d = os.path.join(cars_dir(ac_root), c["folder"])
        if car_is_swapped(d):
            out.append((c, len(list_backups(ac_root, c["folder"])), bool(original_acds(d))))
    return out


def original_acds(car_dir):
    try:
        return sorted(f for f in os.listdir(car_dir) if f.startswith("data.acd.backup_"))
    except OSError:
        return []


def removed_dir(car):
    d = os.path.join(data_dir(), "Removed files", f"{car}_{_stamp()}")
    os.makedirs(d, exist_ok=True)
    return d


def _stash(src, dest_dir):
    if os.path.exists(src):
        shutil.move(src, os.path.join(dest_dir, os.path.basename(src)))
        return True
    return False


def can_factory_reset(ac_root, car):
    d = os.path.join(cars_dir(ac_root), car)
    return bool(original_acds(d) or list_backups(ac_root, car))


def factory_reset(ac_root, car, log=print):
    """Put the car back to how it was before this app ever touched it.

    Uses the car's original data.acd when the first swap put it aside (the true
    original), otherwise the oldest data backup. Whatever is replaced is moved to
    the app's "Removed files" folder, never deleted.
    """
    d = os.path.join(cars_dir(ac_root), car)
    acds = original_acds(d)
    backups = list_backups(ac_root, car)          # newest first
    if not acds and not backups:
        raise SwapError(tr("m.no_original2", car))
    stash = removed_dir(car)
    if acds:
        _stash(os.path.join(d, "data"), stash)
        _stash(os.path.join(d, "data.acd"), stash)
        os.rename(os.path.join(d, acds[0]), os.path.join(d, "data.acd"))
    else:
        restore_backup(ac_root, car, backups[-1], log)
    sfx = sorted(f for f in os.listdir(d) if f.startswith("sfx_backup_"))
    if sfx:
        _stash(os.path.join(d, "sfx"), stash)
        shutil.copytree(os.path.join(d, sfx[0]), os.path.join(d, "sfx"))
    for b in reversed(backups):                   # oldest backup that kept the CM info file
        ub = os.path.join(d, b, "_ui_car.json")
        if os.path.isfile(ub):
            shutil.copy2(ub, ui_json_path(d))
            break
    # tidy up what the swaps left behind, so the car is truly back to stock
    for name in os.listdir(d):
        if name.startswith(("data.acd.backup_", "data.acd.old_", "sfx_backup_", "_physics_swap_tmp_")):
            _stash(os.path.join(d, name), stash)
    if not list_backups(ac_root, car):
        _stash(os.path.join(d, "physics_swap_log.txt"), stash)
    else:
        _note(d, "factory reset to the original")
    log(tr("log.factory", car))
    if not os.listdir(stash):
        os.rmdir(stash)
        return None
    return stash


def remove_swapped_files(ac_root, car, log=print):
    """Move every file this app added or changed out of the car folder, ready for a
    clean reinstall of the car. Nothing is deleted."""
    d = os.path.join(cars_dir(ac_root), car)
    stash = removed_dir(car)
    changed_sound = any(f.startswith("sfx_backup_") for f in os.listdir(d))
    moved = []
    for name in sorted(os.listdir(d)):
        if (name.startswith(SWAP_MARKERS) or name == "physics_swap_log.txt" or name == "data"
                or (name == "sfx" and changed_sound)):
            if _stash(os.path.join(d, name), stash):
                moved.append(name)
    log(tr("log.removed", car, stash))
    return stash, moved


def nice_stamp(ts):
    try:
        return datetime.datetime.strptime(ts, "%Y%m%d_%H%M%S").strftime("%b %d %Y,  %I:%M %p")
    except ValueError:
        return ts


PRESETS = {
    "all": list(PHYSICS_GROUPS),
    "engine": ["engine", "sound", "transmission", "gearbox"],
    "handling": ["suspension", "steering", "mass", "inertia", "tyres", "brakes", "aero"],
}


# =============================================================================
# GUI
# =============================================================================
def run_gui():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
    try:
        from PIL import Image, ImageTk
        HAVE_PIL = True
    except ImportError:
        HAVE_PIL = False

    cfg = load_config()
    C = {}

    def theme_base():
        t = cfg.get("theme", "ember")
        if t == "custom":
            base = dict(THEMES["ember"])
            base.update({k: v for k, v in cfg.get("custom_colors", {}).items() if k in base})
            return base
        return dict(THEMES.get(t, THEMES["ember"]))

    def load_palette():
        C.clear()
        C.update(build_palette(theme_base()))
    load_palette()
    root = tk.Tk()
    from tkinter import font as tkfont
    fams = set(tkfont.families(root))
    FONT = next((f for f in ("Segoe UI", "Inter", "DejaVu Sans", "Liberation Sans", "Arial") if f in fams), "TkDefaultFont")
    MONO = next((f for f in ("Consolas", "DejaVu Sans Mono", "Liberation Mono", "Courier New") if f in fams), "TkFixedFont")
    F = {
        "h1": (FONT, 22, "bold"), "h2": (FONT, 10, "bold"), "big": (FONT, 15, "bold"),
        "body": (FONT, 10), "bodyb": (FONT, 10, "bold"), "small": (FONT, 9),
        "nav": (FONT, 11), "go": (FONT, 13, "bold"), "logo": (FONT, 13, "bold"),
        "list": (FONT, 11), "mono": (MONO, 9), "huge": (FONT, 18, "bold"),
    }

    root.title(f"{APP_NAME} {APP_VERSION}")
    for base in (getattr(sys, "_MEIPASS", ""), app_dir()):
        ico = os.path.join(base, "app.ico") if base else ""
        if ico and os.path.isfile(ico):
            try:
                root.iconbitmap(default=ico)
            except tk.TclError:
                pass
            break
    root.geometry("1260x920")
    root.minsize(1080, 780)
    style = ttk.Style(root)
    style.theme_use("clam")

    def apply_styles():
        root.configure(bg=C["bg"])
        for name, bg in (("TCheckbutton", C["panel"]), ("Bg.TCheckbutton", C["bg"])):
            style.configure(name, background=bg, foreground=C["fg"], font=F["body"],
                            indicatorbackground=C["bg"], indicatorforeground=C["accent"])
            style.map(name, background=[("active", bg)],
                      indicatorbackground=[("selected", C["bg"]), ("active", C["bg"])])
        style.configure("Horizontal.TProgressbar", troughcolor=C["panel"], background=C["accent"],
                        bordercolor=C["panel"], lightcolor=C["accent"], darkcolor=C["accent"])
        style.configure("Vertical.TScrollbar", troughcolor=C["panel"], background=C["panel2"],
                        bordercolor=C["panel"], arrowcolor=C["muted"])
        style.configure("Horizontal.TScale", troughcolor=C["bg"], background=C["accent"], bordercolor=C["panel"],
                        lightcolor=C["accent"], darkcolor=C["accent_dk"], sliderthickness=18)
        style.map("Horizontal.TScale", background=[("active", C["accent_dk"])])
        style.configure("TCombobox", fieldbackground=C["bg"], background=C["panel2"], foreground=C["fg"],
                        arrowcolor=C["fg"], bordercolor=C["line"], lightcolor=C["bg"], darkcolor=C["bg"])
        style.map("TCombobox", fieldbackground=[("readonly", C["bg"])], foreground=[("readonly", C["fg"])],
                  selectbackground=[("readonly", C["bg"])], selectforeground=[("readonly", C["fg"])])
        root.option_add("*TCombobox*Listbox.background", C["bg"])
        root.option_add("*TCombobox*Listbox.foreground", C["fg"])
        root.option_add("*TCombobox*Listbox.selectBackground", C["accent"])
        root.option_add("*TCombobox*Listbox.selectForeground", C["on_accent"])

    LANG[0] = cfg.get("lang", "en") if cfg.get("lang", "en") in STR else "en"
    S = {"cars": [], "busy": False, "log": [], "page": cfg.get("page", "swap"),
         "donor": None, "bodies": [], "ui": None, "log_open": False,
         "preset": cfg.get("preset", "all"), "result": "inplace",
         "custom": set(cfg.get("custom", PHYSICS_GROUPS)),
         "keeps": {k: cfg.get("keeps", {}).get(k, True) for k in KEEP_OPTIONS},
         "opts": {"stats": cfg.get("opts", {}).get("stats", True),
                  "setups": cfg.get("opts", {}).get("setups", True)},
         "more": False, "lib_sel": {}, "bk_car": None, "imgs": {},
         "tune_car": None, "tune_vals": None, "tune_set": {}}
    log_q = queue.Queue()
    ac_var = tk.StringVar(value=cfg.get("ac_root") or guess_ac_root())

    # ------------------------------------------------------------ small helpers
    def log(msg):
        log_q.put(msg)

    def button(parent, text, cmd, kind="plain", **kw):
        colors = {"plain": (C["panel2"], C["line"], C["fg"]),
                  "accent": (C["accent"], C["accent_dk"], C["on_accent"]),
                  "ghost": (parent.cget("bg"), C["panel2"], C["muted"])}[kind]
        b = tk.Label(parent, text=text, bg=colors[0], fg=colors[2], cursor="hand2",
                     font=kw.pop("font", F["bodyb"] if kind != "ghost" else F["body"]),
                     padx=kw.pop("padx", 14), pady=kw.pop("pady", 7), **kw)
        b._colors, b._enabled, b._cmd = colors, True, cmd

        def enter(_):
            if b._enabled:
                b.config(bg=colors[1])

        def leave(_):
            b.config(bg=colors[0] if b._enabled else C["panel2"])

        def click(_):
            if b._enabled and b._cmd:
                b._cmd()
        b.bind("<Enter>", enter)
        b.bind("<Leave>", leave)
        b.bind("<Button-1>", click)
        return b

    def set_enabled(b, on):
        b._enabled = on
        b.config(bg=b._colors[0] if on else C["panel2"], fg=b._colors[2] if on else C["muted"],
                 cursor="hand2" if on else "arrow")

    class Tip:
        def __init__(self, widget, text):
            self.w, self.text, self.win = widget, text, None
            widget.bind("<Enter>", self.show, add="+")
            widget.bind("<Leave>", self.hide, add="+")

        def show(self, _):
            if self.win or not self.text:
                return
            x = self.w.winfo_rootx() + 20
            y = self.w.winfo_rooty() + self.w.winfo_height() + 4
            self.win = tk.Toplevel(self.w)
            self.win.wm_overrideredirect(True)
            self.win.geometry(f"+{x}+{y}")
            tk.Label(self.win, text=self.text, bg=C["panel2"], fg=C["fg"], font=F["small"],
                     justify="left", padx=8, pady=5, relief="solid", bd=1).pack()

        def hide(self, _):
            if self.win:
                self.win.destroy()
                self.win = None

    def heading(parent, title, sub):
        tk.Label(parent, text=title, bg=C["bg"], fg=C["fg"], font=F["h1"]).pack(anchor="w")
        tk.Label(parent, text=sub, bg=C["bg"], fg=C["muted"], font=F["body"]).pack(anchor="w", pady=(0, 12))

    def step_label(parent, text, bg=None):
        tk.Label(parent, text=text, bg=bg or C["bg"], fg=C["accent"], font=F["h2"]).pack(anchor="w", pady=(0, 6))

    def entry(parent, var, bg=None, **kw):
        return tk.Entry(parent, textvariable=var, bg=bg or C["panel"], fg=C["fg"], insertbackground=C["fg"],
                        relief="flat", font=kw.pop("font", F["body"]), highlightthickness=1,
                        highlightbackground=C["line"], highlightcolor=C["accent"], **kw)

    def root_ok(quiet=False):
        r = ac_var.get().strip()
        if not os.path.isdir(cars_dir(r)):
            if not quiet:
                messagebox.showwarning(APP_NAME, tr("m.choose_root"))
            return None
        return r

    def confirm_unpack(cars):
        for c in cars:
            if c and not c["has_data"] and c["has_acd"]:
                if not messagebox.askyesno(APP_NAME, tr("m.ask_unpack", c["name"])):
                    log(tr("m.cancel_unpack", c["name"]))
                    return False
        return True

    def refresh_car(c):
        if not c:
            return None
        return next((x for x in S["cars"] if x["folder"] == c["folder"]), None)

    def load_cars():
        r = ac_var.get().strip()
        if os.path.isdir(cars_dir(r)):
            S["cars"] = find_cars(r)
            cfg["ac_root"] = r
            save_config(cfg)
        else:
            S["cars"] = []
        S["donor"] = refresh_car(S["donor"])
        S["bodies"] = [x for x in (refresh_car(b) for b in S["bodies"]) if x]
        S["tune_car"] = refresh_car(S["tune_car"])
        S["imgs"].clear()
        render()

    def open_path(p):
        try:
            os.startfile(p)  # Windows
        except (AttributeError, OSError):
            messagebox.showinfo(APP_NAME, p)

    def car_dir_of(c):
        return os.path.join(cars_dir(ac_var.get().strip()), c["folder"])

    def remember(c):
        rec = [f for f in cfg.get("recent", []) if f != c["folder"]]
        cfg["recent"] = ([c["folder"]] + rec)[:10]
        save_config(cfg)

    def thumb(path, w, h):
        """PhotoImage of an image file scaled to fit w x h (cached), or None."""
        if not path:
            return None
        key = (path, w, h)
        if key in S["imgs"]:
            return S["imgs"][key]
        img = None
        try:
            if HAVE_PIL:
                im = Image.open(path)
                im.thumbnail((w, h))
                img = ImageTk.PhotoImage(im)
            elif path.lower().endswith(".png"):
                img = tk.PhotoImage(file=path)
                f = max(1, img.width() // w + 1, img.height() // h + 1) if img.width() > w or img.height() > h else 1
                if f > 1:
                    img = img.subsample(f)
        except Exception:  # noqa - a broken picture must never break the app
            img = None
        S["imgs"][key] = img
        return img

    def car_picture(c, w, h):
        r = ac_var.get().strip()
        return thumb(car_preview_image(r, c["folder"]), w, h) or thumb(car_badge(r, c["folder"]), min(w, h), min(w, h))

    # ------------------------------------------------------------ worker thread
    def run_task(fn, on_ok=None):
        if S["busy"]:
            messagebox.showwarning(APP_NAME, tr("m.busy"))
            return
        S["busy"] = True
        set_busy(True)
        result = {}

        def worker():
            try:
                result["value"] = fn()
            except Exception as e:  # noqa
                result["error"] = e

        t = threading.Thread(target=worker, daemon=True)

        def wait():
            if t.is_alive():
                root.after(100, wait)
                return
            S["busy"] = False
            set_busy(False)
            if "error" in result:
                e = result["error"]
                log("ERROR: " + str(e).replace("\n", " "))
                messagebox.showerror(APP_NAME, str(e) if isinstance(e, SwapError) else tr("m.failed", e))
            elif on_ok:
                on_ok(result.get("value"))
        t.start()
        root.after(100, wait)

    def pump():
        try:
            while True:
                msg = log_q.get_nowait()
                S["log"].append(msg)
                if S.get("status_lbl") is not None and S["status_lbl"].winfo_exists():
                    S["status_lbl"].config(text=msg.strip()[:150])
                box = S.get("log_box")
                if box is not None and box.winfo_exists():
                    box.config(state="normal")
                    box.insert("end", msg + "\n")
                    box.see("end")
                    box.config(state="disabled")
        except queue.Empty:
            pass
        root.after(80, pump)

    def set_busy(on):
        pb = S.get("progress")
        if pb is not None and pb.winfo_exists():
            if on:
                pb.pack(side="left", padx=(0, 10))
                pb.start(12)
            else:
                pb.stop()
                pb.pack_forget()
        go = S.get("go_btn")
        if go is not None and go.winfo_exists():
            go.config(text=tr("working") if on else tr("go"))
            if not on:
                update_summary()

    def modal(title, w, h):
        win = tk.Toplevel(root)
        win.title(title)
        win.configure(bg=C["panel"])
        win.transient(root)
        x = root.winfo_rootx() + (root.winfo_width() - w) // 2
        y = root.winfo_rooty() + (root.winfo_height() - h) // 2
        win.geometry(f"{w}x{h}+{max(x, 0)}+{max(y, 0)}")
        win.bind("<Escape>", lambda _: win.destroy())
        pad = tk.Frame(win, bg=C["panel"], padx=20, pady=18)
        pad.pack(fill="both", expand=True)
        return win, pad

    # ------------------------------------------------------------ car chooser
    def choose_car(exclude=(), title=None, multi=False, preselect=()):
        """One car (dict) or, with multi=True, a list of cars. None when cancelled."""
        if not root_ok():
            return None
        title = title or (tr("pick.multi_title") if multi else tr("pick.title"))
        win, pad = modal(title, 980, 640)
        tk.Label(pad, text=title, bg=C["panel"], fg=C["fg"], font=F["big"]).pack(anchor="w")
        if multi:
            tk.Label(pad, text=tr("pick.multi_hint"), bg=C["panel"], fg=C["muted"], font=F["small"]).pack(anchor="w")
        body = tk.Frame(pad, bg=C["panel"])
        body.pack(fill="both", expand=True, pady=(10, 0))
        left = tk.Frame(body, bg=C["panel"])
        left.pack(side="left", fill="both", expand=True)
        right = tk.Frame(body, bg=C["bg"], width=330, padx=14, pady=14)
        right.pack(side="left", fill="y", padx=(14, 0))
        right.pack_propagate(False)

        # search + filters
        tk.Label(left, text=tr("pick.type"), bg=C["panel"], fg=C["muted"], font=F["body"]).pack(anchor="w")
        sv = tk.StringVar()
        e = entry(left, sv, bg=C["bg"], font=F["list"])
        e.pack(fill="x", ipady=6)
        frow = tk.Frame(left, bg=C["panel"])
        frow.pack(fill="x", pady=(8, 4))
        cars = [c for c in S["cars"] if c["folder"] not in set(exclude)]
        brands = sorted({c["brand"] for c in cars if c.get("brand")}, key=str.lower)
        tagcount = {}
        for c in cars:
            for t_ in c.get("tags", []):
                tagcount[t_] = tagcount.get(t_, 0) + 1
        tags = [t_ for t_, _ in sorted(tagcount.items(), key=lambda kv: (-kv[1], kv[0]))][:40]
        bv, tv = tk.StringVar(value=tr("pick.all")), tk.StringVar(value=tr("pick.all"))
        tk.Label(frow, text=tr("pick.brand"), bg=C["panel"], fg=C["muted"], font=F["small"]).pack(side="left")
        cb1 = ttk.Combobox(frow, textvariable=bv, values=[tr("pick.all")] + brands, state="readonly", width=18)
        cb1.pack(side="left", padx=(4, 14))
        tk.Label(frow, text=tr("pick.tag"), bg=C["panel"], fg=C["muted"], font=F["small"]).pack(side="left")
        cb2 = ttk.Combobox(frow, textvariable=tv, values=[tr("pick.all")] + tags, state="readonly", width=18)
        cb2.pack(side="left", padx=(4, 0))
        count = tk.Label(frow, text="", bg=C["panel"], fg=C["muted"], font=F["small"])
        count.pack(side="right")

        lf = tk.Frame(left, bg=C["panel"])
        lf.pack(fill="both", expand=True)
        lb = tk.Listbox(lf, bg=C["bg"], fg=C["fg"], selectbackground=C["accent"], selectforeground=C["on_accent"],
                        relief="flat", activestyle="none", font=F["list"], highlightthickness=0, bd=0,
                        selectmode="multiple" if multi else "browse", exportselection=False)
        sb = ttk.Scrollbar(lf, command=lb.yview)
        lb.configure(yscrollcommand=sb.set)
        lb.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        # preview panel
        pic = tk.Label(right, bg=C["bg"], fg=C["muted"], font=F["small"], width=300, height=170,
                       text=tr("pick.no_img"), compound="center")
        pic.pack(fill="x")
        p_name = tk.Label(right, text="", bg=C["bg"], fg=C["fg"], font=F["bodyb"], wraplength=300, justify="left")
        p_name.pack(anchor="w", pady=(10, 0))
        p_info = tk.Label(right, text="", bg=C["bg"], fg=C["muted"], font=F["small"], wraplength=300, justify="left")
        p_info.pack(anchor="w", pady=(4, 0))
        if not HAVE_PIL:
            tk.Label(right, text=tr("pick.pil"), bg=C["bg"], fg=C["muted"], font=F["small"],
                     wraplength=300, justify="left").pack(side="bottom", anchor="w")

        shown = []
        chosen = set(preselect)
        recent = [f for f in cfg.get("recent", [])]
        result = {"v": None}

        def show_preview(c):
            if not c:
                return
            img = car_picture(c, 300, 170)
            pic.config(image=img or "", text="" if img else tr("pick.no_img"))
            pic.image = img
            p_name.config(text=c["name"])
            bits = [x for x in (c.get("brand"), c.get("cls")) if x]
            info = " · ".join(bits)
            if c.get("tags"):
                info += ("\n" if info else "") + ", ".join(c["tags"][:8])
            info += ("\n" if info else "") + c["folder"]
            info += "\n" + (tr("badge.ready") if c["has_data"] else tr("badge.packed"))
            p_info.config(text=info)

        def fill(*_):
            q = sv.get().lower().strip()
            br = bv.get() if bv.get() != tr("pick.all") else None
            tg = tv.get() if tv.get() != tr("pick.all") else None
            res = [c for c in cars
                   if (not q or q in c["name"].lower() or q in c["folder"].lower() or q in c.get("brand", "").lower())
                   and (not br or c.get("brand") == br) and (not tg or tg in c.get("tags", []))]
            if not q and not br and not tg:
                rec = [next(c for c in res if c["folder"] == f) for f in recent if any(c["folder"] == f for c in res)]
                res = rec + [c for c in res if c not in rec]
            shown[:] = res
            lb.delete(0, "end")
            recs = set(recent) if (not q and not br and not tg) else set()
            for c in shown:
                star = "★ " if c["folder"] in recs else "   "
                tag = "" if c["has_data"] else tr("packed_tag")
                lb.insert("end", f' {star}{c["name"]}      ({c["folder"]}){tag}')
            if multi:
                for i, c in enumerate(shown):
                    if c["folder"] in chosen:
                        lb.selection_set(i)
            elif shown:
                lb.selection_set(0)
                show_preview(shown[0])
            count.config(text=tr("pick.count", len(shown)))
            update_ok()

        def on_select(_=None):
            s = lb.curselection()
            if multi:
                for i, c in enumerate(shown):
                    (chosen.add if lb.selection_includes(i) else chosen.discard)(c["folder"])
                near = lb.nearest(lb.winfo_pointery() - lb.winfo_rooty()) if lb.winfo_ismapped() else None
                if near is not None and 0 <= near < len(shown):
                    show_preview(shown[near])
                update_ok()
            elif s:
                show_preview(shown[s[0]])

        def update_ok():
            if multi:
                ok_btn.config(text=tr("pick.multi_ok", len(chosen)))
                set_enabled(ok_btn, bool(chosen))

        def pick(_=None):
            if multi:
                if chosen:
                    result["v"] = [c for c in S["cars"] if c["folder"] in chosen]
                    win.destroy()
                return
            s = lb.curselection()
            if s:
                result["v"] = shown[s[0]]
                win.destroy()

        def move(d):
            if multi:
                return "break"
            s = lb.curselection()
            i = (s[0] if s else -1) + d
            if 0 <= i < len(shown):
                lb.selection_clear(0, "end")
                lb.selection_set(i)
                lb.see(i)
                show_preview(shown[i])
            return "break"

        bar = tk.Frame(pad, bg=C["panel"])
        bar.pack(fill="x", pady=(12, 0))
        ok_btn = button(bar, tr("pick.ok"), pick, "accent")
        ok_btn.pack(side="right")
        button(bar, tr("pick.cancel"), win.destroy).pack(side="right", padx=8)

        sv.trace_add("write", fill)
        cb1.bind("<<ComboboxSelected>>", fill)
        cb2.bind("<<ComboboxSelected>>", fill)
        e.bind("<Return>", pick)
        e.bind("<Down>", lambda _: move(1))
        e.bind("<Up>", lambda _: move(-1))
        lb.bind("<<ListboxSelect>>", on_select)
        if not multi:
            lb.bind("<Double-Button-1>", pick)
            lb.bind("<Return>", pick)
        fill()
        e.focus_set()
        win.grab_set()
        root.wait_window(win)
        v = result["v"]
        for c in (v if isinstance(v, list) else [v] if v else []):
            remember(c)
        return v

    # ------------------------------------------------------------ layout shell
    NAV = (("swap", "⇄"), ("engines", "⚙"), ("tyres", "◎"), ("tune", "≡"), ("backups", "↺"), ("settings", "◐"))

    def render():
        """(Re)build the whole window."""
        if S["ui"] is not None:
            S["ui"].destroy()
        apply_styles()
        ui = tk.Frame(root, bg=C["bg"])
        ui.pack(fill="both", expand=True)
        S["ui"] = ui

        side = tk.Frame(ui, bg=C["side"], width=230)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Label(side, text="AC PHYSICS\nSWAP", bg=C["side"], fg=C["accent"], font=F["logo"],
                 justify="left").pack(anchor="w", padx=22, pady=(24, 2))
        tk.Label(side, text=f"v{APP_VERSION}", bg=C["side"], fg=C["muted"], font=F["small"]).pack(anchor="w", padx=22, pady=(0, 24))
        for key, icon in NAV:
            active = S["page"] == key
            row = tk.Frame(side, bg=C["panel"] if active else C["side"], cursor="hand2")
            row.pack(fill="x", padx=10, pady=2)
            tk.Frame(row, bg=C["accent"] if active else C["side"], width=4).pack(side="left", fill="y")
            lbl = tk.Label(row, text=f"  {icon}   {tr('nav.' + key)}", bg=row.cget("bg"),
                           fg=C["fg"] if active else C["muted"], font=F["nav"], anchor="w", pady=10)
            lbl.pack(side="left", fill="x", expand=True)
            for wdg in (row, lbl):
                wdg.bind("<Button-1>", lambda _e, k=key: go_page(k))
            if not active:
                def hov(_e, r=row, l=lbl, on=True):
                    r.config(bg=C["panel"] if on else C["side"])
                    l.config(bg=C["panel"] if on else C["side"])
                for wdg in (row, lbl):
                    wdg.bind("<Enter>", hov)
                    wdg.bind("<Leave>", lambda e, r=row, l=lbl: hov(e, r, l, False))

        bottom = tk.Frame(side, bg=C["side"])
        bottom.pack(side="bottom", fill="x", padx=22, pady=18)
        tk.Label(bottom, text=tr("game_folder"), bg=C["side"], fg=C["muted"], font=F["h2"]).pack(anchor="w")
        ok = os.path.isdir(cars_dir(ac_var.get().strip()))
        tk.Label(bottom, text=tr("folder_ok", len(S["cars"])) if ok else tr("folder_bad"), bg=C["side"],
                 fg=C["good"] if ok else C["warn"], font=F["body"], wraplength=190, justify="left").pack(anchor="w", pady=(4, 0))
        path = ac_var.get().strip()
        pl = tk.Label(bottom, text=(("…" + path[-30:]) if len(path) > 31 else path) or "-", bg=C["side"],
                      fg=C["muted"], font=F["small"], wraplength=190, justify="left")
        pl.pack(anchor="w", pady=(2, 6))
        Tip(pl, path)
        brow = tk.Frame(bottom, bg=C["side"])
        brow.pack(fill="x")

        def browse():
            d = filedialog.askdirectory(title=tr("pick_root"))
            if d:
                ac_var.set(os.path.normpath(d))
                if not os.path.isdir(cars_dir(ac_var.get())):
                    messagebox.showwarning(APP_NAME, tr("m.no_root"))
                load_cars()
        button(brow, tr("change"), browse, padx=10, pady=4).pack(side="left")
        button(brow, "↻", load_cars, padx=10, pady=4).pack(side="left", padx=6)

        main = tk.Frame(ui, bg=C["bg"])
        main.pack(side="left", fill="both", expand=True)
        strip = tk.Frame(main, bg=C["panel"])
        strip.pack(side="bottom", fill="x")
        inner = tk.Frame(strip, bg=C["panel"], padx=16, pady=6)
        inner.pack(fill="x")
        S["progress"] = ttk.Progressbar(inner, mode="indeterminate", length=120)
        last = S["log"][-1].strip()[:150] if S["log"] else tr("status.ready")
        S["status_lbl"] = tk.Label(inner, text=last, bg=C["panel"], fg=C["muted"], font=F["small"], anchor="w")
        S["status_lbl"].pack(side="left", fill="x", expand=True)
        box = tk.Text(strip, height=9, bg=C["bg"], fg=C["fg"], relief="flat", font=F["mono"],
                      padx=12, pady=8, highlightthickness=0)
        box.insert("end", "\n".join(S["log"][-400:]) + ("\n" if S["log"] else ""))
        box.see("end")
        box.config(state="disabled")
        S["log_box"] = box

        def toggle_log():
            S["log_open"] = not S["log_open"]
            (box.pack(fill="x") if S["log_open"] else box.pack_forget())
            tb.config(text=tr("details_hide") if S["log_open"] else tr("details_show"))
        tb = button(inner, tr("details_hide") if S["log_open"] else tr("details_show"), toggle_log,
                    "ghost", padx=6, pady=0, font=F["small"])
        tb.pack(side="right")
        if S["log_open"]:
            box.pack(fill="x")
        if S["busy"]:
            set_busy(True)

        page = tk.Frame(main, bg=C["bg"], padx=34, pady=24)
        page.pack(fill="both", expand=True)
        {"swap": page_swap, "engines": lambda p: page_lib(p, "engines"),
         "tyres": lambda p: page_lib(p, "tyres"), "tune": page_tune, "backups": page_backups,
         "settings": page_settings}.get(S["page"], page_swap)(page)

    def go_page(key):
        S["page"] = key
        cfg["page"] = key
        save_config(cfg)
        render()

    def tile(parent, title, desc, selected, on_click):
        border = tk.Frame(parent, bg=C["accent"] if selected else C["line"], padx=2, pady=2, cursor="hand2")
        body = tk.Frame(border, bg=C["panel2"] if selected else C["panel"], padx=14, pady=10, cursor="hand2")
        body.pack(fill="both", expand=True)
        t = tk.Label(body, text=("◉  " if selected else "○  ") + title, bg=body.cget("bg"), fg=C["fg"],
                     font=F["bodyb"], anchor="w", justify="left")
        t.pack(anchor="w")
        d = tk.Label(body, text=desc, bg=body.cget("bg"), fg=C["muted"], font=F["small"], anchor="w", justify="left")
        d.pack(anchor="w", pady=(3, 0))
        for w in (border, body, t, d):
            w.bind("<Button-1>", lambda _e: on_click())
        return border

    def car_card(parent, car, title, hint, on_pick, cars=None, on_multi=None):
        """Card showing one picked car (with picture) or several, or a 'Choose' button."""
        has = bool(car or cars)
        fr = tk.Frame(parent, bg=C["panel"], padx=16, pady=12, highlightthickness=1,
                      highlightbackground=C["accent"] if has else C["line"])
        tk.Label(fr, text=title, bg=C["panel"], fg=C["accent"], font=F["h2"]).pack(anchor="w")
        tk.Label(fr, text=hint, bg=C["panel"], fg=C["muted"], font=F["small"]).pack(anchor="w")
        if cars and len(cars) > 1:
            tk.Label(fr, text=tr("cars_n", len(cars)), bg=C["panel"], fg=C["fg"], font=F["big"]).pack(anchor="w", pady=(8, 0))
            names = ", ".join(c["name"] for c in cars[:3])
            if len(cars) > 3:
                names += " " + tr("cars_more", len(cars) - 3)
            tk.Label(fr, text=names, bg=C["panel"], fg=C["muted"], font=F["small"], wraplength=380,
                     justify="left").pack(anchor="w")
            row = tk.Frame(fr, bg=C["panel"])
            row.pack(fill="x", pady=(8, 0))
            button(row, tr("change_car"), on_multi, padx=10, pady=3, font=F["small"]).pack(side="right")
            return fr
        car = car or (cars[0] if cars else None)
        if car:
            top = tk.Frame(fr, bg=C["panel"])
            top.pack(fill="x", pady=(8, 0))
            img = car_picture(car, 128, 72)
            if img:
                il = tk.Label(top, image=img, bg=C["panel"], cursor="hand2")
                il.image = img
                il.pack(side="left", padx=(0, 12))
                il.bind("<Button-1>", lambda _e: on_pick())
            txt = tk.Frame(top, bg=C["panel"])
            txt.pack(side="left", fill="x", expand=True)
            n = tk.Label(txt, text=car["name"], bg=C["panel"], fg=C["fg"], font=F["big"], anchor="w",
                         cursor="hand2", wraplength=260 if img else 380, justify="left")
            n.pack(anchor="w")
            n.bind("<Button-1>", lambda _e: on_pick())
            tk.Label(txt, text=car["folder"], bg=C["panel"], fg=C["muted"], font=F["small"]).pack(anchor="w")
            row = tk.Frame(fr, bg=C["panel"])
            row.pack(fill="x", pady=(8, 0))
            packed = not car["has_data"]
            tk.Label(row, text=tr("badge.packed") if packed else tr("badge.ready"), bg=C["panel"],
                     fg=C["warn"] if packed else C["good"], font=F["small"], wraplength=210,
                     justify="left").pack(side="left")
            button(row, tr("change_car"), on_pick, padx=10, pady=3, font=F["small"]).pack(side="right")
            button(row, tr("open_folder"), lambda: open_path(car_dir_of(car)), "ghost", padx=8, pady=3,
                   font=F["small"]).pack(side="right", padx=4)
        else:
            button(fr, tr("choose_car"), on_pick, "plain", font=F["bodyb"], pady=14).pack(fill="x", pady=(10, 2))
            if on_multi:
                button(fr, tr("multi_pick"), on_multi, "ghost", padx=0, pady=2, font=F["small"]).pack(anchor="w")
        return fr

    # ------------------------------------------------------------ page: swap
    def page_swap(p):
        heading(p, tr("swap.title"), tr("swap.sub"))
        bodies = S["bodies"]
        multi = len(bodies) > 1
        b_name = bodies[0]["name"] if len(bodies) == 1 else tr("car2")
        cards = tk.Frame(p, bg=C["bg"])
        cards.pack(fill="x")
        cards.columnconfigure(0, weight=1, uniform="c")
        cards.columnconfigure(2, weight=1, uniform="c")

        def pick_donor():
            c = choose_car(exclude=[b["folder"] for b in bodies], title=tr("card.donor").split("   ", 1)[-1].capitalize())
            if c:
                S["donor"] = c
                render()

        def pick_body():
            c = choose_car(exclude=[S["donor"]["folder"]] if S["donor"] else [],
                           title=tr("card.body").split("   ", 1)[-1].capitalize())
            if c:
                S["bodies"] = [c]
                render()

        def pick_many():
            cs = choose_car(exclude=[S["donor"]["folder"]] if S["donor"] else [], multi=True,
                            preselect=[b["folder"] for b in bodies])
            if cs:
                S["bodies"] = cs
                render()

        car_card(cards, S["donor"], tr("card.donor"), tr("card.donor_hint"), pick_donor).grid(row=0, column=0, sticky="nsew")
        tk.Label(cards, text="➜", bg=C["bg"], fg=C["accent"], font=(FONT, 24, "bold")).grid(row=0, column=1, padx=14)
        car_card(cards, None, tr("card.body"), tr("card.body_hint"), pick_body, cars=bodies,
                 on_multi=pick_many).grid(row=0, column=2, sticky="nsew")

        # step 3
        s3 = tk.Frame(p, bg=C["bg"])
        s3.pack(fill="x", pady=(14, 0))
        step_label(s3, tr("step3"))
        tiles = tk.Frame(s3, bg=C["bg"])
        tiles.pack(fill="x")
        for i, key in enumerate(("all", "engine", "handling", "custom")):
            tiles.columnconfigure(i, weight=1, uniform="t")

            def choose(k=key):
                S["preset"] = k
                cfg["preset"] = k
                save_config(cfg)
                render()
            tile(tiles, tr(f"preset.{key}"), tr(f"preset.{key}_d"), S["preset"] == key, choose).grid(
                row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
        if S["preset"] == "custom":
            box = tk.Frame(s3, bg=C["panel"], padx=14, pady=8)
            box.pack(fill="x", pady=(8, 0))
            for i, g in enumerate(PHYSICS_GROUPS):
                v = tk.BooleanVar(value=g in S["custom"])

                def toggled(g=g, v=v):
                    (S["custom"].add if v.get() else S["custom"].discard)(g)
                    cfg["custom"] = sorted(S["custom"])
                    save_config(cfg)
                    update_summary()
                ttk.Checkbutton(box, text=tr("g." + g), variable=v, command=toggled).grid(
                    row=i // 6, column=i % 6, sticky="w", padx=(0, 16), pady=1)

        # step 4
        s4 = tk.Frame(p, bg=C["bg"])
        s4.pack(fill="x", pady=(14, 0))
        step_label(s4, tr("step4"))
        res = tk.Frame(s4, bg=C["bg"])
        res.pack(fill="x")
        res.columnconfigure(0, weight=1, uniform="r")
        res.columnconfigure(1, weight=1, uniform="r")

        def set_res(k):
            S["result"] = k
            render()
        tile(res, tr("res.inplace_n", len(bodies)) if multi else tr("res.inplace", b_name), tr("res.inplace_d"),
             S["result"] == "inplace", lambda: set_res("inplace")).grid(row=0, column=0, sticky="nsew")
        tile(res, tr("res.clone_n", len(bodies)) if multi else tr("res.clone"), tr("res.clone_d", b_name),
             S["result"] == "clone", lambda: set_res("clone")).grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        if "name_var" not in S:
            S["name_var"], S["clone_var"] = tk.StringVar(), tk.StringVar()
            S["name_var"].trace_add("write", lambda *_: update_summary())
            S["clone_var"].trace_add("write", lambda *_: update_summary())
        name_row = tk.Frame(s4, bg=C["bg"])
        name_row.pack(fill="x", pady=(8, 0))
        if multi:
            if S["result"] == "clone":
                tk.Label(name_row, text=tr("res.clone_auto", S["donor"]["name"] if S["donor"] else tr("car1")),
                         bg=C["bg"], fg=C["muted"], font=F["body"]).pack(side="left")
        else:
            if S["result"] == "clone":
                if not S["clone_var"].get() and bodies and S["donor"]:
                    S["clone_var"].set(f'{bodies[0]["name"]} ({S["donor"]["name"]})')
                tk.Label(name_row, text=tr("clone_name_lbl"), bg=C["bg"], fg=C["fg"], font=F["body"]).pack(side="left")
                var = S["clone_var"]
            else:
                tk.Label(name_row, text=tr("new_name_lbl"), bg=C["bg"], fg=C["muted"], font=F["body"]).pack(side="left")
                var = S["name_var"]
            entry(name_row, var).pack(side="left", fill="x", expand=True, padx=(10, 0), ipady=5)

        # more options
        mo = tk.Frame(p, bg=C["bg"])
        mo.pack(fill="x", pady=(6, 0))

        def toggle_more():
            S["more"] = not S["more"]
            render()
        button(mo, tr("more_hide") if S["more"] else tr("more_show"), toggle_more, "ghost", padx=0, pady=2).pack(anchor="w")
        if S["more"]:
            kb = tk.Frame(mo, bg=C["panel"], padx=14, pady=8)
            kb.pack(fill="x", pady=(4, 0))
            d_name = S["donor"]["name"] if S["donor"] else tr("car1")
            items = [("keep", k, tr("keep." + k, b_name), tr("tip." + k)) for k in KEEP_OPTIONS]
            items += [("opt", "stats", tr("opt.stats"), tr("tip.stats")),
                      ("opt", "setups", tr("opt.setups", d_name), tr("tip.setups"))]
            for i, (kind, k, text, tip) in enumerate(items):
                store = S["keeps"] if kind == "keep" else S["opts"]
                v = tk.BooleanVar(value=store[k])

                def changed(store=store, k=k, v=v, kind=kind):
                    store[k] = v.get()
                    cfg["keeps" if kind == "keep" else "opts"] = dict(store)
                    save_config(cfg)
                    update_summary()
                cb = ttk.Checkbutton(kb, text=text + "   ⓘ", variable=v, command=changed)
                cb.grid(row=i // 2, column=i % 2, sticky="w", padx=(0, 24), pady=1)
                Tip(cb, tip)

        # summary + preview + go
        bottom = tk.Frame(p, bg=C["bg"])
        bottom.pack(fill="x", pady=(12, 0))
        sumf = tk.Frame(bottom, bg=C["panel"], padx=16, pady=12)
        sumf.pack(side="left", fill="both", expand=True)
        S["summary"] = tk.Label(sumf, text="", bg=C["panel"], fg=C["fg"], font=F["body"], justify="left",
                                anchor="w", wraplength=560)
        S["summary"].pack(fill="both", expand=True, anchor="w")
        S["go_btn"] = button(bottom, tr("working") if S["busy"] else tr("go"), do_swap, "accent",
                             font=F["go"], padx=26, pady=18)
        S["go_btn"].pack(side="right", padx=(10, 0), fill="y")
        S["pv_btn"] = button(bottom, tr("preview_btn"), show_preview, "plain", padx=16, pady=18)
        S["pv_btn"].pack(side="right", padx=(10, 0), fill="y")
        update_summary()

    def chosen_groups():
        if S["preset"] == "custom":
            return [g for g in PHYSICS_GROUPS if g in S["custom"]]
        return PRESETS.get(S["preset"], PHYSICS_GROUPS)

    def ready():
        d, bodies, groups = S["donor"], S["bodies"], chosen_groups()
        if not d or not bodies:
            return False, tr("sum.need_both")
        if not groups:
            return False, tr("sum.nothing")
        if S["result"] == "clone" and len(bodies) == 1 and not S["clone_var"].get().strip():
            return False, tr("sum.need_name")
        return True, ""

    def update_summary():
        lbl = S.get("summary")
        if lbl is None or not lbl.winfo_exists():
            return
        ok, text = ready()
        if ok:
            d, bodies, groups = S["donor"], S["bodies"], chosen_groups()
            clone = S["result"] == "clone"
            if len(bodies) > 1:
                text = tr("sum.batch_clone", len(bodies), d["name"]) if clone else tr("sum.batch", len(bodies), d["name"])
            elif clone:
                text = tr("sum.clone", S["clone_var"].get().strip(), bodies[0]["name"], d["name"])
            else:
                nn = S["name_var"].get().strip()
                text = tr("sum.inplace", bodies[0]["name"] + (f" (“{nn}”)" if nn else ""), d["name"])
            text += "\n" + (tr("sum.parts_all") if set(groups) == set(PHYSICS_GROUPS)
                            else tr("sum.parts", ", ".join(tr("g." + g).lower() for g in groups)))
            text += "\n" + (tr("sum.keeps") if all(S["keeps"].values()) else tr("sum.keeps_some", d["name"]))
            text += "  " + (tr("sum.original", bodies[0]["name"] if len(bodies) == 1 else tr("car2"))
                            if clone else tr("sum.backup"))
        lbl.config(text=text, fg=C["fg"] if ok else C["muted"])
        for key in ("go_btn", "pv_btn"):
            b = S.get(key)
            if b is not None and b.winfo_exists() and not S["busy"]:
                set_enabled(b, ok)

    def setups_dir_or_none():
        if not S["opts"]["setups"]:
            return None
        return setups_root(cfg.get("setups_root", ""))

    def show_preview():
        ok, _ = ready()
        r = root_ok()
        if not ok or not r:
            return
        d, b = S["donor"], S["bodies"][0]
        groups, keeps = chosen_groups(), dict(S["keeps"])

        def shown(v):
            before, after, ref, warn = v
            win, pad = modal(tr("pv.title"), 820, 600)
            tk.Label(pad, text=tr("pv.title"), bg=C["panel"], fg=C["fg"], font=F["big"]).pack(anchor="w")
            if len(S["bodies"]) > 1:
                tk.Label(pad, text=tr("pv.batch", len(S["bodies"])), bg=C["panel"], fg=C["muted"], font=F["small"]).pack(anchor="w")
            tb = tk.Frame(pad, bg=C["panel"])
            tb.pack(fill="x", pady=(12, 0))
            heads = ["", tr("pv.col_now", b["name"]), tr("pv.col_after"), tr("pv.col_donor", d["name"])]
            for j, h in enumerate(heads):
                tb.columnconfigure(j, weight=1 if j else 0, uniform=None if j == 0 else "pv")
                tk.Label(tb, text=h, bg=C["panel"], fg=C["accent"], font=F["h2"], anchor="w",
                         wraplength=200, justify="left").grid(row=0, column=j, sticky="w", padx=(0, 12), pady=(0, 6))
            for i, k in enumerate(STAT_ORDER, start=1):
                nv, av, dv = before.get(k), after.get(k), ref.get(k)
                if nv is None and av is None:
                    continue
                bg = C["bg"] if i % 2 else C["panel"]
                changed = fmt_stat(k, nv) != fmt_stat(k, av)
                cells = [(tr("st." + k), C["muted"], F["body"]), (fmt_stat(k, nv), C["fg"], F["body"]),
                         (fmt_stat(k, av), C["accent"] if changed else C["fg"], F["bodyb"] if changed else F["body"]),
                         (fmt_stat(k, dv), C["muted"], F["body"])]
                for j, (txt, fg, fnt) in enumerate(cells):
                    tk.Label(tb, text=txt, bg=bg, fg=fg, font=fnt, anchor="w", padx=8, pady=4).grid(
                        row=i, column=j, sticky="nsew")
            for kind, mm, direction in warn:
                msg = tr("pv." + kind, d["name"], mm, tr("pv." + direction)) if kind != "track_diff" else tr("pv.track_diff", mm)
                tk.Label(pad, text=("✓  " if kind == "tyre_kept" else "⚠  ") + msg, bg=C["panel"],
                         fg=C["good"] if kind == "tyre_kept" else C["warn"], font=F["body"], wraplength=760,
                         justify="left").pack(anchor="w", pady=(10, 0))
            tk.Label(pad, text=tr("pv.note_power"), bg=C["panel"], fg=C["muted"], font=F["small"],
                     wraplength=760, justify="left").pack(anchor="w", pady=(10, 0))
            bar = tk.Frame(pad, bg=C["panel"])
            bar.pack(side="bottom", fill="x")

            def now():
                win.destroy()
                do_swap(confirm=False)
            button(bar, tr("pv.swap_now"), now, "accent").pack(side="right")
            button(bar, tr("pv.close"), win.destroy).pack(side="right", padx=8)
            win.grab_set()
        log(tr("pv.loading"))
        run_task(lambda: preview_swap(r, d["folder"], b["folder"], groups, keeps), shown)

    def do_swap(confirm=True):
        r = root_ok()
        ok, _ = ready()
        if not r or not ok:
            return
        d, bodies, groups = S["donor"], list(S["bodies"]), chosen_groups()
        clone = S["result"] == "clone"
        keeps, opts = dict(S["keeps"]), dict(S["opts"])
        sdir = setups_dir_or_none()
        if len(bodies) > 1:
            q = tr("m.confirm_batch_clone", len(bodies), d["name"]) if clone else tr("m.confirm_batch", len(bodies), d["name"])
        else:
            cname = S["clone_var"].get().strip()
            q = tr("m.confirm_clone", cname, bodies[0]["name"], d["name"]) if clone else \
                tr("m.confirm_swap", bodies[0]["name"], d["name"])
        if confirm and not messagebox.askyesno(APP_NAME, q):
            return
        if not confirm_unpack([d] + bodies):
            return
        cname = S["clone_var"].get().strip()
        nn = "" if clone else S["name_var"].get().strip()

        def work():
            errors, done = [], 0
            for b in bodies:
                try:
                    if len(bodies) > 1:
                        cn = f'{b["name"]} ({d["name"]})' if clone else ""
                        swap_physics(r, d["folder"], b["folder"], groups, keeps, cn, "", log,
                                     update_stats=opts["stats"], setups_dir=sdir)
                    else:
                        swap_physics(r, d["folder"], b["folder"], groups, keeps, cname if clone else "", nn, log,
                                     update_stats=opts["stats"], setups_dir=sdir)
                    done += 1
                except Exception as e:  # noqa - keep going with the other cars
                    if len(bodies) == 1:
                        raise
                    errors.append(f'{b["name"]}: {e}')
                    log(f"ERROR {b['name']}: {e}")
            return done, errors

        def finished(v):
            done, errors = v
            S["name_var"].set("")
            S["clone_var"].set("")
            load_cars()
            if len(bodies) > 1:
                messagebox.showinfo(APP_NAME, tr("m.done_batch", done, len(bodies)))
                if errors:
                    messagebox.showwarning(APP_NAME, tr("m.batch_errors", "\n".join(errors[:15])))
            else:
                messagebox.showinfo(APP_NAME, tr("m.done_swap", cname if clone else (nn or bodies[0]["name"])))
        run_task(work, finished)

    # ------------------------------------------------------------ page: library
    def page_lib(p, kind):
        engine = kind == "engines"
        heading(p, tr(f"lib.title.{kind}"), tr(f"lib.sub.{kind}"))
        body = tk.Frame(p, bg=C["bg"])
        body.pack(fill="both", expand=True)
        left = tk.Frame(body, bg=C["bg"], width=420)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        right = tk.Frame(body, bg=C["panel"], padx=24, pady=22)
        right.pack(side="left", fill="both", expand=True, padx=(16, 0))

        def save_flow():
            r = root_ok()
            if not r:
                return
            c = choose_car(title=tr(f"lib.save.{kind}").strip("+ "))
            if not c:
                return
            dlg, pad = modal(tr("dlg.save_title"), 460, 240 if engine else 200)
            tk.Label(pad, text=c["name"], bg=C["panel"], fg=C["fg"], font=F["big"]).pack(anchor="w")
            tk.Label(pad, text=tr("dlg.name"), bg=C["panel"], fg=C["muted"], font=F["body"]).pack(anchor="w", pady=(10, 2))
            nv = tk.StringVar(value=c["name"])
            en = entry(pad, nv, bg=C["bg"])
            en.pack(fill="x", ipady=5)
            en.select_range(0, "end")
            en.focus_set()
            sv = tk.BooleanVar(value=True)
            if engine:
                ttk.Checkbutton(pad, text=tr("dlg.with_sound"), variable=sv).pack(anchor="w", pady=(10, 0))

            def go(_=None):
                name = nv.get().strip()
                if not name:
                    messagebox.showwarning(APP_NAME, tr("m.need_name"), parent=dlg)
                    return
                if lib_exists(kind, name) and not messagebox.askyesno(APP_NAME, tr(f"m.lib_exists_{kind}", name), parent=dlg):
                    return
                dlg.destroy()
                if not confirm_unpack([c]):
                    return

                def ok(_):
                    S["lib_sel"][kind] = safe_folder_name(name)
                    render()
                    messagebox.showinfo(APP_NAME, tr("m.lib_saved", name))
                run_task(lambda: save_to_lib(kind, r, c["folder"], name, engine and sv.get(), log), ok)
            en.bind("<Return>", go)
            bar = tk.Frame(pad, bg=C["panel"])
            bar.pack(side="bottom", fill="x")
            button(bar, tr("dlg.save"), go, "accent").pack(side="right")
            button(bar, tr("pick.cancel"), dlg.destroy).pack(side="right", padx=8)
            dlg.grab_set()

        button(left, tr(f"lib.save.{kind}"), save_flow, "accent", pady=10).pack(fill="x")
        tk.Label(left, text=tr(f"lib.saved.{kind}"), bg=C["bg"], fg=C["accent"], font=F["h2"]).pack(anchor="w", pady=(20, 6))
        entries = list_lib(kind)
        sel = S["lib_sel"].get(kind)
        if sel not in [e["folder"] for e in entries]:
            sel = entries[0]["folder"] if entries else None
            S["lib_sel"][kind] = sel
        if not entries:
            tk.Label(left, text=tr(f"lib.empty.{kind}"), bg=C["panel"], fg=C["muted"], font=F["body"],
                     justify="center", pady=40).pack(fill="x")
        else:
            lf = tk.Frame(left, bg=C["bg"])
            lf.pack(fill="both", expand=True)
            for e in entries:
                active = e["folder"] == sel
                row = tk.Frame(lf, bg=C["panel2"] if active else C["panel"], padx=14, pady=9, cursor="hand2",
                               highlightthickness=1, highlightbackground=C["accent"] if active else C["panel"])
                row.pack(fill="x", pady=(0, 4))
                t = tk.Label(row, text=("⚙   " if engine else "◎   ") + e.get("name", e["folder"]) +
                             ("   ♪" if e.get("has_sound") else ""), bg=row.cget("bg"), fg=C["fg"], font=F["bodyb"], anchor="w")
                t.pack(anchor="w")
                s_ = tk.Label(row, text=e.get("source_car", ""), bg=row.cget("bg"), fg=C["muted"], font=F["small"], anchor="w")
                s_.pack(anchor="w", padx=(26, 0))
                for w in (row, t, s_):
                    w.bind("<Button-1>", lambda _e, f=e["folder"]: (S["lib_sel"].__setitem__(kind, f), render()))
        button(left, tr("lib.open"), lambda: open_path(lib_dir(kind)), "ghost", padx=0).pack(side="bottom", anchor="w", pady=(8, 0))

        e = next((x for x in entries if x["folder"] == sel), None)
        if not e:
            tk.Label(right, text=tr("lib.pick"), bg=C["panel"], fg=C["muted"], font=F["body"]).pack(expand=True)
            return
        ename = e.get("name", e["folder"])
        tk.Label(right, text=("⚙  " if engine else "◎  ") + ename, bg=C["panel"], fg=C["fg"], font=F["big"],
                 wraplength=520, justify="left").pack(anchor="w")
        if e.get("source_car"):
            tk.Label(right, text=tr("lib.from", e["source_car"]), bg=C["panel"], fg=C["muted"], font=F["body"]).pack(anchor="w", pady=(8, 0))
        if e.get("created"):
            try:
                when = datetime.datetime.fromisoformat(e["created"]).strftime("%b %d %Y")
            except ValueError:
                when = e["created"]
            tk.Label(right, text=tr("lib.saved_on", when), bg=C["panel"], fg=C["muted"], font=F["body"]).pack(anchor="w")
        specs = (e.get("ui") or {}).get("specs") or {}
        if engine and (specs.get("bhp") or specs.get("torque")):
            tk.Label(right, text="  ·  ".join(x for x in (specs.get("bhp"), specs.get("torque")) if x), bg=C["panel"],
                     fg=C["fg"], font=F["bodyb"]).pack(anchor="w", pady=(8, 0))
        if engine:
            tk.Label(right, text=tr("lib.sound_yes") if e.get("has_sound") else tr("lib.sound_no"), bg=C["panel"],
                     fg=C["good"] if e.get("has_sound") else C["muted"], font=F["body"]).pack(anchor="w", pady=(8, 0))
        else:
            tk.Label(right, text=tr("lib.tyres_note"), bg=C["panel"], fg=C["muted"], font=F["small"],
                     wraplength=520, justify="left").pack(anchor="w", pady=(8, 0))
        use_sound = tk.BooleanVar(value=True)

        def put():
            r = root_ok()
            if not r:
                return
            c = choose_car(title=tr(f"lib.put.{kind}").rstrip("…"))
            if not c:
                return
            if not messagebox.askyesno(APP_NAME, tr("m.lib_confirm_apply", ename, c["name"])):
                return
            if not confirm_unpack([c]):
                return

            def ok(_):
                load_cars()
                messagebox.showinfo(APP_NAME, tr("m.lib_applied", ename, c["name"]))
            run_task(lambda: apply_from_lib(kind, r, c["folder"], e, engine and use_sound.get(), log,
                                            keeps=dict(S["keeps"]), update_stats=S["opts"]["stats"]), ok)

        def delete():
            if messagebox.askyesno(APP_NAME, tr("m.lib_confirm_delete", ename)):
                try:
                    delete_lib(kind, e)
                except OSError as ex:
                    messagebox.showerror(APP_NAME, str(ex))
                S["lib_sel"][kind] = None
                render()

        act = tk.Frame(right, bg=C["panel"])
        act.pack(side="bottom", fill="x")
        if engine and e.get("has_sound"):
            ttk.Checkbutton(act, text=tr("lib.use_sound"), variable=use_sound).pack(anchor="w", pady=(0, 10))
        button(act, tr(f"lib.put.{kind}"), put, "accent", font=F["go"], pady=14).pack(fill="x")
        button(act, tr("lib.delete"), delete, "ghost", padx=0).pack(anchor="e", pady=(10, 0))

    # ------------------------------------------------------------ page: tune & tools
    def page_tune(p):
        heading(p, tr("tune.title"), tr("tune.sub"))
        r = root_ok(quiet=True)
        car = S["tune_car"]

        def pick():
            c = choose_car(title=tr("tune.pick").rstrip("…"))
            if not c:
                return
            S["tune_car"], S["tune_vals"], S["tune_set"] = c, None, {}
            render()
            run_task(lambda: tune_values(r, c["folder"], log), lambda v: (S.__setitem__("tune_vals", v), render()))

        top = tk.Frame(p, bg=C["bg"])
        top.pack(fill="x")
        car_card(top, car, tr("tune.car"), "", pick).pack(side="left", fill="x", expand=True)
        if not car:
            return
        vals = S["tune_vals"]
        if vals is None:
            tk.Label(p, text=tr("tune.loading"), bg=C["bg"], fg=C["muted"], font=F["body"]).pack(anchor="w", pady=20)
            return
        cols = tk.Frame(p, bg=C["bg"])
        cols.pack(fill="both", expand=True, pady=(16, 0))
        left = tk.Frame(cols, bg=C["panel"], padx=20, pady=16)
        left.pack(side="left", fill="both", expand=True)
        right = tk.Frame(cols, bg=C["panel"], padx=20, pady=16, width=340)
        right.pack(side="left", fill="y", padx=(16, 0))
        right.pack_propagate(False)
        step_label(left, tr("tune.sliders"), bg=C["panel"])
        ts = S["tune_set"]
        w0 = vals.get("weight")
        lock0 = vals.get("steer_lock")
        specs = [
            ("power", tr("tune.power"), -50, 100, 1, 0, "power" in vals),
            ("weight", tr("tune.weight"), int(w0 * 0.5) if w0 else 0, int(w0 * 1.5) if w0 else 1, 5, int(w0 or 0), bool(w0)),
            ("grip", tr("tune.grip"), -30, 30, 1, 0, "grip" in vals),
            ("brakes", tr("tune.brakes"), -50, 50, 1, 0, "brakes" in vals),
            ("steer", tr("tune.steer"), 90, 1080, 10, int(lock0 or 0), bool(lock0)),
        ]
        grid = tk.Frame(left, bg=C["panel"])
        grid.pack(fill="x")
        grid.columnconfigure(1, weight=1)

        def describe(key, v):
            if key == "power":
                return f"{v:+d}%" + (f"   →   ~{vals['power'] * (1 + v / 100):.0f} hp" if "power" in vals else "")
            if key == "weight":
                return f"{v} kg   ({v - int(w0):+d} kg)"
            if key == "steer":
                return f"{v}°   ({v - int(lock0):+d}°)"
            return f"{v:+d}%"

        labels = {}
        for i, (key, title, lo, hi, step, default, avail) in enumerate(specs):
            tk.Label(grid, text=title, bg=C["panel"], fg=C["fg"], font=F["bodyb"], anchor="w").grid(
                row=i * 2, column=0, sticky="w", pady=(10, 0))
            if not avail:
                tk.Label(grid, text=tr("tune.na"), bg=C["panel"], fg=C["muted"], font=F["small"]).grid(
                    row=i * 2, column=1, sticky="w", padx=12, pady=(10, 0))
                continue
            var = tk.DoubleVar(value=ts.get(key, default))
            lab = tk.Label(grid, text=describe(key, int(var.get())), bg=C["panel"], fg=C["accent"], font=F["body"], anchor="e")
            lab.grid(row=i * 2, column=1, sticky="e", pady=(10, 0))
            labels[key] = lab

            def moved(_v, key=key, var=var, lab=lab, step=step):
                ts[key] = int(round(float(var.get()) / step) * step)
                lab.config(text=describe(key, ts[key]))
            sc = ttk.Scale(grid, from_=lo, to=hi, orient="horizontal", variable=var, command=moved, length=420)
            sc.grid(row=i * 2 + 1, column=0, columnspan=2, sticky="ew", pady=(4, 0))
            ts.setdefault(key, default)

        tk.Label(left, text=tr("tune.note"), bg=C["panel"], fg=C["muted"], font=F["small"]).pack(anchor="w", pady=(14, 0))
        bar = tk.Frame(left, bg=C["panel"])
        bar.pack(fill="x", pady=(10, 0))

        def changes():
            ch = {}
            if ts.get("power"):
                ch["power_pct"] = ts["power"]
            if w0 and ts.get("weight") and ts["weight"] != int(w0):
                ch["weight"] = ts["weight"]
            if ts.get("grip"):
                ch["grip_pct"] = ts["grip"]
            if ts.get("brakes"):
                ch["brake_pct"] = ts["brakes"]
            if lock0 and ts.get("steer") and ts["steer"] != int(lock0):
                ch["steer_lock"] = ts["steer"]
            return ch

        def apply():
            ch = changes()
            if not ch:
                messagebox.showinfo(APP_NAME, tr("m.tune_nothing"))
                return
            lines = []
            for key, title, *_ in specs:
                if key in ts and key in labels and ((key in ("power", "grip", "brakes") and ts[key]) or
                                                    (key == "weight" and "weight" in ch) or (key == "steer" and "steer_lock" in ch)):
                    lines.append(f"{title}:  {describe(key, ts[key])}")
            if not messagebox.askyesno(APP_NAME, tr("tune.confirm", car["name"], "\n".join(lines))):
                return
            if not confirm_unpack([car]):
                return

            def ok(v):
                S["tune_vals"], S["tune_set"] = v, {}
                S["tune_car"] = refresh_car(car) or car
                load_cars()
                messagebox.showinfo(APP_NAME, tr("tune.done", car["name"]))
            run_task(lambda: (tune_car(r, car["folder"], update_stats=S["opts"]["stats"], log=log, **ch),
                              tune_values(r, car["folder"]))[1], ok)

        def reset():
            S["tune_set"] = {}
            render()
        button(bar, tr("tune.apply"), apply, "accent", font=F["go"], pady=12).pack(side="left")
        button(bar, tr("tune.reset"), reset, "ghost").pack(side="left", padx=10)

        # tools
        step_label(right, tr("tune.tools"), bg=C["panel"])
        tk.Label(right, text=tr("tune.pack"), bg=C["panel"], fg=C["fg"], font=F["bodyb"]).pack(anchor="w", pady=(4, 0))
        tk.Label(right, text=tr("tune.pack_d"), bg=C["panel"], fg=C["muted"], font=F["small"], wraplength=290,
                 justify="left").pack(anchor="w", pady=(2, 6))

        def pack():
            if not messagebox.askyesno(APP_NAME, tr("tune.pack_confirm", car["name"])):
                return

            def ok(_):
                load_cars()
                messagebox.showinfo(APP_NAME, tr("tune.packed", car["name"]))
            run_task(lambda: pack_acd(r, car["folder"], log), ok)
        pb = button(right, tr("tune.pack"), pack)
        pb.pack(anchor="w")
        if not car["has_data"]:
            set_enabled(pb, False)
        tk.Label(right, text=tr("open_folder"), bg=C["panel"], fg=C["fg"], font=F["bodyb"]).pack(anchor="w", pady=(20, 0))
        tk.Label(right, text=tr("tune.open_d"), bg=C["panel"], fg=C["muted"], font=F["small"], wraplength=290,
                 justify="left").pack(anchor="w", pady=(2, 6))
        button(right, tr("open_folder"), lambda: open_path(car_dir_of(car))).pack(anchor="w")

    # ------------------------------------------------------------ page: backups
    def page_backups(p):
        r = root_ok(quiet=True)
        head = tk.Frame(p, bg=C["bg"])
        head.pack(fill="x")
        hl = tk.Frame(head, bg=C["bg"])
        hl.pack(side="left", fill="x", expand=True)
        heading(hl, tr("bk.title"), tr("bk.sub"))
        items = swapped_cars(r, S["cars"]) if r else []
        with_bk = [(c, n) for c, n, _ in items if n]
        if with_bk:
            total = sum(backup_size(r, c["folder"], b) for c, _ in with_bk for b in list_backups(r, c["folder"]))
            hr = tk.Frame(head, bg=C["bg"])
            hr.pack(side="right", anchor="n")
            tk.Label(hr, text=tr("bk.used", nice_size(total)), bg=C["bg"], fg=C["muted"], font=F["body"]).pack(anchor="e")
            button(hr, tr("bk.cleanup"), lambda: cleanup_dialog(r, with_bk), padx=12, pady=5).pack(anchor="e", pady=(6, 0))
        body = tk.Frame(p, bg=C["bg"])
        body.pack(fill="both", expand=True)
        left = tk.Frame(body, bg=C["bg"], width=360)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        right = tk.Frame(body, bg=C["panel"], padx=24, pady=20)
        right.pack(side="left", fill="both", expand=True, padx=(16, 0))
        tk.Label(left, text=tr("bk.cars"), bg=C["bg"], fg=C["accent"], font=F["h2"]).pack(anchor="w", pady=(0, 6))
        if not items:
            tk.Label(left, text=tr("bk.none"), bg=C["panel"], fg=C["muted"], font=F["body"], pady=40).pack(fill="x")
            tk.Label(right, text=tr("bk.pick"), bg=C["panel"], fg=C["muted"], font=F["body"]).pack(expand=True)
            return
        if S["bk_car"] not in [c["folder"] for c, _, _ in items]:
            S["bk_car"] = items[0][0]["folder"]
        for c, n, _ in items:
            active = c["folder"] == S["bk_car"]
            row = tk.Frame(left, bg=C["panel2"] if active else C["panel"], padx=14, pady=8, cursor="hand2",
                           highlightthickness=1, highlightbackground=C["accent"] if active else C["panel"])
            row.pack(fill="x", pady=(0, 4))
            t = tk.Label(row, text=c["name"], bg=row.cget("bg"), fg=C["fg"], font=F["bodyb"], anchor="w")
            t.pack(anchor="w")
            s_ = tk.Label(row, text=tr("bk.count", n) if n else tr("bk.no_backup_tag"), bg=row.cget("bg"),
                          fg=C["muted"] if n else C["warn"], font=F["small"])
            s_.pack(anchor="w")
            for w in (row, t, s_):
                w.bind("<Button-1>", lambda _e, f=c["folder"]: (S.__setitem__("bk_car", f), render()))

        car, nbk, has_acd = next(x for x in items if x[0]["folder"] == S["bk_car"])
        hdr = tk.Frame(right, bg=C["panel"])
        hdr.pack(fill="x")
        tk.Label(hdr, text=tr("bk.list", car["name"].upper()), bg=C["panel"], fg=C["accent"], font=F["h2"]).pack(side="left")
        button(hdr, tr("open_folder"), lambda: open_path(car_dir_of(car)), "ghost", padx=4, pady=0,
               font=F["small"]).pack(side="right")
        backups = list_backups(r, car["folder"])
        lst = tk.Frame(right, bg=C["panel"])
        lst.pack(fill="both", expand=True, pady=(10, 0))
        if backups:
            notes = backup_notes(r, car["folder"])
            if S.get("bk_sel") not in backups:
                S["bk_sel"] = backups[0]
            for b in backups[:12]:
                active = b == S["bk_sel"]
                row = tk.Frame(lst, bg=C["panel2"] if active else C["bg"], padx=14, pady=7, cursor="hand2",
                               highlightthickness=1, highlightbackground=C["accent"] if active else C["bg"])
                row.pack(fill="x", pady=(0, 4))
                line = tk.Frame(row, bg=row.cget("bg"))
                line.pack(fill="x")
                t = tk.Label(line, text=("◉  " if active else "○  ") + nice_stamp(b[len("data_backup_"):]),
                             bg=row.cget("bg"), fg=C["fg"], font=F["bodyb"], anchor="w")
                t.pack(side="left")
                sz = tk.Label(line, text=nice_size(backup_size(r, car["folder"], b)), bg=row.cget("bg"),
                              fg=C["muted"], font=F["small"])
                sz.pack(side="right")
                s_ = tk.Label(row, text=tr("bk.what", notes.get(b, tr("bk.unknown"))), bg=row.cget("bg"),
                              fg=C["muted"], font=F["small"], anchor="w", wraplength=520, justify="left")
                s_.pack(anchor="w", padx=(22, 0))
                for w in (row, line, t, sz, s_):
                    w.bind("<Button-1>", lambda _e, x=b: (S.__setitem__("bk_sel", x), render()))
        else:
            tk.Label(lst, text=tr("bk.none_for"), bg=C["panel"], fg=C["fg"], font=F["bodyb"], anchor="w").pack(anchor="w")
            tk.Label(lst, text=tr("bk.acd_found") if has_acd else tr("bk.no_original"), bg=C["panel"],
                     fg=C["good"] if has_acd else C["warn"], font=F["body"], wraplength=480, justify="left",
                     anchor="w").pack(anchor="w", pady=(6, 0))

        def done_msg(text):
            load_cars()
            messagebox.showinfo(APP_NAME, text)

        def restore():
            b = S["bk_sel"]
            if not messagebox.askyesno(APP_NAME, tr("bk.confirm_restore", car["name"], nice_stamp(b[len("data_backup_"):]))):
                return
            run_task(lambda: restore_backup(r, car["folder"], b, log), lambda _: done_msg(tr("m.restored")))

        def factory():
            if not messagebox.askyesno(APP_NAME, tr("bk.confirm_factory", car["name"])):
                return
            run_task(lambda: factory_reset(r, car["folder"], log), lambda _: done_msg(tr("m.restored")))

        def remove():
            where = os.path.join(data_dir(), "Removed files")
            if not messagebox.askyesno(APP_NAME, tr("bk.confirm_remove", car["name"], where)):
                return
            run_task(lambda: remove_swapped_files(r, car["folder"], log),
                     lambda v: done_msg(tr("bk.removed", car["name"], v[0])))

        def delete():
            b = S["bk_sel"]
            if not messagebox.askyesno(APP_NAME, tr("bk.confirm_delete", nice_stamp(b[len("data_backup_"):]))):
                return
            if b == backups[-1] and not has_acd and not messagebox.askyesno(
                    APP_NAME, tr("bk.confirm_delete_original"), icon="warning"):
                return
            try:
                delete_backup(r, car["folder"], b)
            except OSError as ex:
                messagebox.showerror(APP_NAME, str(ex))
            render()

        act = tk.Frame(right, bg=C["panel"])
        act.pack(side="bottom", fill="x", pady=(10, 0))
        row = tk.Frame(act, bg=C["panel"])
        row.pack(fill="x")
        if backups:
            row.columnconfigure(0, weight=3)
            row.columnconfigure(1, weight=2)
            button(row, tr("bk.restore"), restore, "accent", font=F["go"], pady=14).grid(row=0, column=0, sticky="ew")
            ob = button(row, "↺  " + tr("bk.original"), factory, font=F["bodyb"], pady=14)
            ob.grid(row=0, column=1, sticky="ew", padx=(8, 0))
            Tip(ob, tr("bk.original_d"))
        elif has_acd:
            row.columnconfigure(0, weight=1)
            fb = button(row, "↺  " + tr("bk.factory"), factory, "accent", font=F["go"], pady=14)
            fb.grid(row=0, column=0, sticky="ew")
            Tip(fb, tr("bk.factory_d"))
        low = tk.Frame(act, bg=C["panel"])
        low.pack(fill="x", pady=(10, 0))
        rb = button(low, tr("bk.remove"), remove, "plain" if not (backups or has_acd) else "ghost",
                    padx=12 if not (backups or has_acd) else 0)
        rb.pack(side="left")
        Tip(rb, tr("bk.remove_d"))
        if backups:
            button(low, tr("bk.delete"), delete, "ghost", padx=0).pack(side="right")

    def cleanup_dialog(r, items):
        win, pad = modal(tr("cl.title"), 520, 260)
        tk.Label(pad, text=tr("cl.title"), bg=C["panel"], fg=C["fg"], font=F["big"]).pack(anchor="w")
        row = tk.Frame(pad, bg=C["panel"])
        row.pack(fill="x", pady=(14, 0))
        tk.Label(row, text=tr("cl.keep"), bg=C["panel"], fg=C["fg"], font=F["body"]).pack(side="left")
        kv = tk.IntVar(value=cfg.get("cleanup_keep", 3))
        tk.Spinbox(row, from_=0, to=50, textvariable=kv, width=4, bg=C["bg"], fg=C["fg"], buttonbackground=C["panel2"],
                   relief="flat", insertbackground=C["fg"], font=F["body"]).pack(side="left", padx=10)
        ov = tk.BooleanVar(value=True)
        ttk.Checkbutton(pad, text=tr("cl.keep_orig"), variable=ov).pack(anchor="w", pady=(12, 0))

        def go():
            try:
                keep = max(0, int(kv.get()))
            except (tk.TclError, ValueError):
                keep = 3
            cfg["cleanup_keep"] = keep
            save_config(cfg)
            win.destroy()
            run_task(lambda: cleanup_backups(r, [c["folder"] for c, _ in items], keep, ov.get(), log),
                     lambda v: (render(), messagebox.showinfo(APP_NAME, tr("cl.done", v[0], nice_size(v[1])))))
        bar = tk.Frame(pad, bg=C["panel"])
        bar.pack(side="bottom", fill="x")
        button(bar, tr("cl.go"), go, "accent").pack(side="right")
        button(bar, tr("pick.cancel"), win.destroy).pack(side="right", padx=8)
        win.grab_set()

    # ------------------------------------------------------------ page: settings
    def page_settings(p):
        from tkinter import colorchooser
        heading(p, tr("set.title"), tr("set.sub"))
        step_label(p, tr("set.lang"))
        lr = tk.Frame(p, bg=C["bg"])
        lr.pack(fill="x")

        def set_lang(code):
            LANG[0] = code
            cfg["lang"] = code
            save_config(cfg)
            render()
        for i, (code, name) in enumerate(LANG_NAMES):
            lr.columnconfigure(i, weight=1, uniform="l")
            tile(lr, name, code.upper(), LANG[0] == code, lambda c=code: set_lang(c)).grid(
                row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))

        tk.Frame(p, bg=C["bg"], height=18).pack()
        step_label(p, tr("set.theme"))
        tg = tk.Frame(p, bg=C["bg"])
        tg.pack(fill="x")
        current = cfg.get("theme", "ember")

        def set_theme(name):
            cfg["theme"] = name
            if name == "custom" and not cfg.get("custom_colors"):
                cfg["custom_colors"] = dict(THEMES["ember"])
            save_config(cfg)
            load_palette()
            render()

        for i, name in enumerate(list(THEMES) + ["custom"]):
            tg.columnconfigure(i % 4, weight=1, uniform="th")
            base = dict(THEMES["ember"], **cfg.get("custom_colors", {})) if name == "custom" else THEMES[name]
            sel = current == name
            border = tk.Frame(tg, bg=C["accent"] if sel else C["line"], padx=2, pady=2, cursor="hand2")
            border.grid(row=i // 4, column=i % 4, sticky="nsew", padx=(0 if i % 4 == 0 else 8, 0), pady=(0, 8))
            pal = build_palette(base)
            prev = tk.Frame(border, bg=pal["bg"], padx=10, pady=8, cursor="hand2")
            prev.pack(fill="both", expand=True)
            title = tk.Label(prev, text=("◉  " if sel else "○  ") + tr("theme." + name), bg=pal["bg"],
                             fg=pal["fg"], font=F["bodyb"], anchor="w")
            title.pack(anchor="w")
            card = tk.Frame(prev, bg=pal["panel"], padx=8, pady=6)
            card.pack(fill="x", pady=(6, 0))
            line = tk.Label(card, text="Formula 1  ➜  Mini", bg=pal["panel"], fg=pal["muted"], font=F["small"], anchor="w")
            line.pack(side="left")
            chip = tk.Label(card, text="  GO  ", bg=pal["accent"], fg=pal["on_accent"], font=F["small"])
            chip.pack(side="right")
            for w in (border, prev, title, card, line, chip):
                w.bind("<Button-1>", lambda _e, n=name: set_theme(n))

        tk.Frame(p, bg=C["bg"], height=10).pack()
        step_label(p, tr("set.custom"))
        cc = tk.Frame(p, bg=C["panel"], padx=16, pady=10)
        cc.pack(fill="x")
        tk.Label(cc, text=tr("set.custom_d"), bg=C["panel"], fg=C["muted"], font=F["small"]).grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))
        base_now = theme_base()

        def pick(key):
            got = colorchooser.askcolor(color=base_now[key], title=tr("set.pick_title"), parent=root)
            if got and got[1]:
                colors = dict(base_now)
                colors[key] = got[1]
                cfg["custom_colors"], cfg["theme"] = colors, "custom"
                save_config(cfg)
                load_palette()
                render()
        for i, key in enumerate(("accent", "bg", "panel", "fg")):
            rr, cc_ = 1 + i // 2, (i % 2) * 2
            sw = tk.Label(cc, text="", bg=base_now[key], width=4, height=1, cursor="hand2", relief="solid", bd=1)
            sw.grid(row=rr, column=cc_, sticky="w", pady=3)
            lb = tk.Label(cc, text=f"{tr('col.' + key)}    {base_now[key].upper()}", bg=C["panel"], fg=C["fg"],
                          font=F["body"], cursor="hand2", anchor="w")
            lb.grid(row=rr, column=cc_ + 1, sticky="w", padx=(10, 40), pady=3)
            for w in (sw, lb):
                w.bind("<Button-1>", lambda _e, k=key: pick(k))

        def reset():
            cfg["custom_colors"], cfg["theme"] = dict(THEMES["ember"]), "ember"
            save_config(cfg)
            load_palette()
            render()
        button(cc, tr("set.reset"), reset, "ghost", padx=0).grid(row=3, column=0, columnspan=4, sticky="w", pady=(6, 0))

        # setups folder
        tk.Frame(p, bg=C["bg"], height=14).pack()
        step_label(p, tr("set.setups"))
        sr = tk.Frame(p, bg=C["panel"], padx=16, pady=10)
        sr.pack(fill="x")
        sp = setups_root(cfg.get("setups_root", ""))
        tk.Label(sr, text=sp or tr("set.setups_none"), bg=C["panel"], fg=C["fg"] if sp else C["warn"],
                 font=F["body"], anchor="w").pack(side="left", fill="x", expand=True)

        def change_setups():
            d = filedialog.askdirectory(title=tr("set.setups"))
            if d:
                cfg["setups_root"] = os.path.normpath(d)
                save_config(cfg)
                render()
        button(sr, tr("change"), change_setups, padx=10, pady=4).pack(side="right")

    # ------------------------------------------------------------ start
    def on_close():
        save_config(cfg)
        root.destroy()
    root.protocol("WM_DELETE_WINDOW", on_close)
    if ac_var.get().strip() and os.path.isdir(cars_dir(ac_var.get().strip())):
        S["cars"] = find_cars(ac_var.get().strip())
        if S["cars"]:
            log(tr("log.found", len(S["cars"])))
    render()
    pump()
    root.mainloop()


if __name__ == "__main__":
    run_gui()
