


class MapEditorController:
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
        
    def start_map_editor(self):
        longueur_text = self.view.longueur_input.text.strip()
        largeur_text = self.view.largeur_input.text.strip()

        if longueur_text == "" or largeur_text == "":
            self.view.set_message("longueur ou largeur manquant")
            return

        try:
            longueur = int(longueur_text)
            largeur = int(largeur_text)
        except ValueError:
            self.view.set_message("la longueur et la largeur doivent être des nombres")
            return

        if longueur < 1 or largeur < 1:
            self.view.set_message("la longueur et la largeur doivent être superieur à 0")
            return
        
        from frontend.views.map_grid_editor_view import MapGridEditorView
        
        map_grid_editor_view = MapGridEditorView(self.app, largeur, longueur)
        self.app.screen_manager.set_view(map_grid_editor_view)
        
            
        