
from model .user_model import UserModel 
from model .student_model import StudentModel 
from model .registration_model import RegistrationModel 
from view .admin_view import AdminView 
import logging 


class AdminController :

    def __init__ (self ,main_controller ,user_id ):
        self .main_controller =main_controller 
        self .user_id =user_id 
        self .user_model =UserModel ()
        self .student_model =StudentModel ()
        self .registration_model =RegistrationModel ()

        self .view =AdminView ()
        self .view .set_controller (self )
        logging .debug (f"AdminController initialized for user_id={user_id }")

        # Set welcome name immediately after view is created and controller is set
        try :
            logging.debug(f"AdminController: Setting welcome name for user_id={self.user_id}")
            self ._apply_welcome_name ()
            logging.debug("AdminController: Welcome name set successfully")
        except Exception as e:
            logging.error(f"AdminController: Error setting welcome name: {e}")
            pass

        self .load_all_data ()

    def _apply_welcome_name (self ):
        try :
            logging.debug(f"AdminController._apply_welcome_name: user_id={self.user_id}")
            rec =self .user_model .get_user_by_id (self .user_id )
        except Exception :
            rec =None 

        name =''
        try :
            name =(rec .get ('display_name')or '').strip ()if rec else ''
        except Exception :
            name =''

        if not name :
            try :
                username =(rec .get ('username')or '').strip ()if rec else ''
                if username and '@'in username :
                    name =username .split ('@',1 )[0 ]
                else :
                    name =username 
            except Exception :
                name =''

        logging.debug(f"AdminController._apply_welcome_name: extracted name='{name}'")

        try :
            if hasattr (self .view ,'set_welcome_name'):
                self .view .set_welcome_name (name )
                logging.debug(f"AdminController._apply_welcome_name: called view.set_welcome_name('{name}')")
            else:
                logging.warning("AdminController._apply_welcome_name: view does not have set_welcome_name method")
        except Exception as e:
            logging.error(f"AdminController._apply_welcome_name: Error setting welcome name: {e}") 

    def show (self ):
        try :
            if hasattr (self .view ,"showMaximized"):
                self .view .showMaximized ()
            else :
                self .view .show ()
        except Exception :
            try :
                self .view .show ()
            except Exception :
                pass 

    def show_dashboard (self ):
        try :
            self ._apply_welcome_name ()
        except Exception :
            pass 
        self .load_all_data ()
        try :
            self .view .set_main_content (self .view .default_content_area )
        except Exception :
            try :
                self .view .show ()
            except Exception :
                pass 

    def show_student_management (self ):
        try :
            from controller .admin_student_records_controller import AdminStudentRecordsController 

            ctrl =AdminStudentRecordsController (self )
            view =ctrl .open_view (parent =self .view )

            try :
                if hasattr (self .view ,'set_main_content'):
                    self .view .set_main_content (view )
                    self .current_controller =ctrl 
                    return 
            except Exception :
                pass 

            try :
                if view is not None :
                    view .show ()
            except Exception :
                pass 
        except Exception :
            pass 

    def show_staff_accounts (self ):
        try :
            from controller .admin_staff_controller import AdminStaffController 

            ctrl =AdminStaffController (self )
            view =ctrl .open_view (parent =self .view )

            try :
                if hasattr (self .view ,'set_main_content'):
                    self .view .set_main_content (view )
                    self .current_controller =ctrl 
                    return 
            except Exception :
                pass 

            try :
                if view is not None :
                    view .show ()
            except Exception :
                pass 
        except Exception :
            pass 

    def show_reports (self ):
        try :
            from controller .admin_report_controller import AdminReportController 

            ctrl =AdminReportController (self )
            view =ctrl .open_view (parent =self .view )

            try :
                if hasattr (self .view ,'set_main_content'):
                    self .view .set_main_content (view )
                    self .current_controller =ctrl 
                    return 
            except Exception :
                pass 

            try :
                if view is not None :
                    view .show ()
            except Exception :
                pass 
        except Exception :

            pass 

    def load_all_data (self ):


        try :
            users =self .user_model .get_all_users ()or []
        except Exception :
            users =[]

        try :
            self .view .load_users (users )
        except Exception :
            pass 


        try :
            students =self .student_model .get_all_students ()or []
        except Exception :
            students =[]

        try :
            self .view .load_students (students )
        except Exception :
            pass 


        try :
            regs =self .registration_model .get_all_registrations ()or []
        except Exception :
            regs =[]

        try :
            self .view .load_registrations (regs )
        except Exception :
            pass 


        try :
            counts =self .get_strand_counts ()or {}
            self .view .update_pie_chart (counts ,{})
        except Exception :
            logging .exception ("Chart update failed")

    def get_strand_counts (self ):
        try :
            if not hasattr (self ,"registration_model")or self .registration_model is None :
                self .registration_model =RegistrationModel ()
            return self .registration_model .get_strand_counts (only_approved =False )or {}
        except Exception :
            return {}

    def logout (self ):
        try :
            self .view .close ()
        except Exception :
            pass 
        try :
            self .main_controller .show_login ()
        except Exception :
            pass 

    def close_view (self ):
        try :
            self .view .close ()
        except Exception :
            pass 