
from uuid import uuid4

from frontend.services.api_client import ApiClientError

class MapGridEditorController:
    def __init__(
        self,
        app,
        view
    ):
        self.app = app
        self.view = view

    def back_to_main_menu(self):
            from frontend.views.main_menu_view import MainMenuView
    
            main_menu_view = MainMenuView(self.app)
            self.app.screen_manager.set_view(main_menu_view)
    
    def save_map(self):
        name_map = self.view.name_map_input.text.strip()
        if name_map == "":
            return self.view.set_message("name map requit")
            
        map_id = uuid4().hex[:8]
        map_caracter_list = []
        
        for line in self.view.layout:
            map_caracter_list.append("".join(line))
            
        try:
            self.app.api_client.create_map(
                map_id,
                name_map,
                map_caracter_list
            )
            self.back_to_main_menu()
        except ApiClientError as error:
            self.view.set_message(str(error))
            
    def back_map_editor(self):
            from frontend.views.map_editor_view import MapEditeurView
    
            map_editor_view = MapEditeurView(self.app)
            self.app.screen_manager.set_view(map_editor_view)

            
        








