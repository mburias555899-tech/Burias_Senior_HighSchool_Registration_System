
from model .user_model import UserModel 
import logging 


class LoginController :

    def __init__ (self ,view ,main_controller ):
        logging .debug ("LoginController.__init__ start")
        self .view =view 
        self .user_model =UserModel ()
        self .main_controller =main_controller 
        logging .debug ("LoginController.__init__ end")

    def login (self ,username ,password ):


        if not username or not password :
            self .view .show_error ("Please enter username and password")
            return 


        result =self .user_model .authenticate (username ,password )

        if not result :
            self .view .show_error ("Invalid username or password")
            return 

        if "error"in result :
            code =result ["error"]
            if code =="NOT_FOUND":
                self .view .show_error ("Account does not exist")
            elif code =="INVALID_PASSWORD":
                self .view .show_error ("Incorrect password")
            elif code =="INACTIVE":
                self .view .show_error ("Your account is inactive. Contact registrar.")
            else :
                self .view .show_error ("Login failed")
            return 


        user_id =result .get ("user_id")
        role =result .get ("role")



        role_norm =(role or "").strip ().lower ()


        try :
            if role_norm =="admin":
                self .main_controller .show_admin_dashboard (user_id )
                self .view .show_success ("Welcome, Admin")
            elif role_norm =="registrar":
                self .main_controller .show_registrar_dashboard (user_id )

                self .view .show_success ("Welcome, Registrar")
            elif role_norm =="student":

                self .main_controller .show_student_dashboard (user_id )
            else :
                self .view .show_error ("Unknown user role")
        except Exception :

            import traceback 
            tb =traceback .format_exc ()
            try :
                self .view .show_error (f"Failed to open dashboard:\n{tb }")
            except Exception :

                print ("Failed to open dashboard:")
                print (tb )
