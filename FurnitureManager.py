import adsk.core, adsk.fusion, adsk.cam, traceback
import json
import os

# --- ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ ---
_app = adsk.core.Application.get()
_ui  = _app.userInterface
_paletteId = 'FurnitureMaterialManager'
_commandId = 'OpenMaterialManagerBtn'
_handlers = []

# Исправленный расчет путей для исключения ERR_INVALID_URL
_currentDir = os.path.dirname(__file__)
# Используем .replace('\\', '/') для корректного URL в браузере палитры
_htmlPath = os.path.join(_currentDir, 'ui', 'index.html').replace('\\', '/')
_jsonPath = os.path.join(_currentDir, 'data', 'materials.json').replace('\\', '/')

# --- ЛОГИКА ДАННЫХ ---
def load_materials():
    if not os.path.exists(_jsonPath):
        os.makedirs(os.path.dirname(_jsonPath), exist_ok=True)
        with open(_jsonPath, 'w', encoding='utf-8') as f:
            json.dump([], f)
        return []
    try:
        with open(_jsonPath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save_materials(materials):
    try:
        os.makedirs(os.path.dirname(_jsonPath), exist_ok=True)
        with open(_jsonPath, 'w', encoding='utf-8') as f:
            json.dump(materials, f, ensure_ascii=False, indent=4)
    except:
        _ui.messageBox(f"Ошибка сохранения JSON")

# --- ОБРАБОТЧИКИ СОБЫТИЙ ПАЛИТРЫ ---
class MyHTMLEventHandler(adsk.core.HTMLEventHandler):
    def notify(self, args):
        try:
            data = json.loads(args.data)
            action = data.get('action')
            palette = _ui.palettes.itemById(_paletteId)
            if not palette: return

            if action == 'ready':
                palette.sendInfoToHTML('update_list', json.dumps(load_materials()))
            elif action == 'save_material':
                mats = load_materials()
                mats.append(data['payload'])
                save_materials(mats)
                palette.sendInfoToHTML('update_list', json.dumps(mats))
            elif action == 'delete_material':
                index = data['payload']
                mats = load_materials()
                if 0 <= index < len(mats):
                    mats.pop(index)
                    save_materials(mats)
                palette.sendInfoToHTML('update_list', json.dumps(mats))
        except:
            _ui.messageBox(f'Ошибка палитры:\n{traceback.format_exc()}')

# --- ОБРАБОТКА КНОПКИ ---
class MyCommandCreatedHandler(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        try:
            palette = _ui.palettes.itemById(_paletteId)
            if not palette:
                palette = _ui.palettes.add(_paletteId, 'Материалы Mebe-App', _htmlPath, True, True, True, 450, 600)
                palette.dockingState = adsk.core.PaletteDockingStates.PaletteDockStateRight
                onHTMLEvent = MyHTMLEventHandler()
                palette.incomingFromHTML.add(onHTMLEvent)
                _handlers.append(onHTMLEvent)
            palette.isVisible = True
        except:
            _ui.messageBox(f'Ошибка открытия окна:\n{traceback.format_exc()}')

# --- ЗАПУСК ---
def run(context):
    try:
        # 1. Очистка старой команды, если она осталась в памяти
        old_cmd = _ui.commandDefinitions.itemById(_commandId)
        if old_cmd: old_cmd.deleteMe()

        # 2. Создание команды
        cmdDef = _ui.commandDefinitions.addButtonDefinition(_commandId, 'Мебель: material', 'Менеджер материалов')
        onCreated = MyCommandCreatedHandler()
        cmdDef.commandCreated.add(onCreated)
        _handlers.append(onCreated)

        # 3. Добавление в интерфейс (Modify Panel)
        solidWS = _ui.workspaces.itemById('FusionSolidEnvironment')
        panel = solidWS.toolbarPanels.itemById('ModifyPanel')
        if not panel: panel = solidWS.toolbarPanels.itemById('SolidCreatePanel')

        if panel:
            # Удаляем старую кнопку из панели перед добавлением новой
            old_ctrl = panel.controls.itemById(_commandId)
            if old_ctrl: old_ctrl.deleteMe()
            
            control = panel.controls.addCommand(cmdDef)
            control.isPromoted = True
            control.isVisible = True
        
        _ui.messageBox('Аддин успешно запущен!') # Для проверки, что код дошел до конца

    except:
        _ui.messageBox(f'Ошибка запуска:\n{traceback.format_exc()}')

def stop(context):
    try:
        palette = _ui.palettes.itemById(_paletteId)
        if palette: palette.deleteMe()
        cmdDef = _ui.commandDefinitions.itemById(_commandId)
        if cmdDef: cmdDef.deleteMe()
    except: pass