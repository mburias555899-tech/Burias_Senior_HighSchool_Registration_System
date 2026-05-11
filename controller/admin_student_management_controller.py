from model .user_model import UserModel 
from model .transaction_model import TransactionModel 
import json 


class AdminStudentManagementController :

    def __init__ (self ,main_controller ):
        self .main_controller =main_controller 
        self .user_model =UserModel ()

    def _get_actor_user_id (self ):
        try :
            mc =self .main_controller 
            if mc is None :
                return None 
            uid =getattr (mc ,'user_id',None )
            return int (uid )if uid is not None else None 
        except Exception :
            return None 

    def _log_account_transaction (self ,transaction_type ,affected_account ,validation ,status ='Success'):
        try :
            payload ={
            'type':'account_audit',
            'affected_account':str (affected_account or '').strip (),
            'validation':str (validation or '').strip (),
            'status':str (status or 'Success').strip (),
            'source':'student_records',
            }
            tx =TransactionModel ()
            tx .create_transaction (
            registration_id =None ,
            transaction_type =transaction_type ,
            description =json .dumps (payload ,default =str ),
            performed_by =self ._get_actor_user_id (),
            )
        except Exception :
            pass 

    def add_student (self ,data :dict ):
        username =(data .get ("email")or "").strip ()
        password =data .get ("password")or ""

        if not username or not password :
            raise ValueError ("Email and password are required")

        created_id =self .user_model .create_user (username ,password ,role ="STUDENT",status ="ACTIVE")
        if not created_id :
            return None 

        try :
            self ._log_account_transaction (
            transaction_type ='Created Student Account',
            affected_account =username ,
            validation ='Student account successfully created',
            status ='Success',
            )
        except Exception :
            pass 


        try :
            if hasattr (self ,'main_controller')and self .main_controller is not None and hasattr (self .main_controller ,'load_all_data'):
                try :
                    self .main_controller .load_all_data ()
                except Exception :
                    pass 
        except Exception :
            pass 

        return {
        "user_id":created_id ,
        "username":username ,
        "role":"STUDENT",
        "status":"ACTIVE"
        }

    def get_all_students_for_view (self ):
        try :
            users =self .user_model .get_all_users ()or []
        except Exception :
            users =[]

        normalized =[]
        for u in users :

            try :
                role_val =(u .get ('role')or '').strip ().lower ()
            except Exception :
                role_val =''
            if role_val and role_val !='student':
                continue 

            stu_code =u .get ('student_code')or None 
            if not stu_code :
                try :
                    uid =u .get ('user_id')
                    if uid is None :
                        stu_code =''
                    else :
                        stu_code =f"STU-{int (uid ):03d}"
                except Exception :
                    stu_code =str (u .get ('user_id')or '')

            normalized .append ({
            "user_id":u .get ("user_id"),
            "username":u .get ("username"),
            "role":u .get ("role"),
            "status":u .get ("status"),
            "created_at":u .get ("created_at"),
            "student_code":stu_code 
            })

        return normalized 

    def delete_student (self ,user_id ):
        try :
            affected_account =''
            try :
                rec =self .user_model .get_user_by_id (user_id )or {}
                affected_account =(rec .get ('username')or '').strip ()
            except Exception :
                affected_account =''

            current_user_id = getattr(self, 'current_user_id', None)
            ok =self .user_model .update_user (user_id ,status ='INACTIVE', performed_by=current_user_id)

            if ok :
                try :
                    self ._log_account_transaction (
                    transaction_type ='Archived Student Account',
                    affected_account =affected_account or f'User #{user_id }',
                    validation ='Student account archived from Student Records',
                    status ='Success',
                    )
                except Exception :
                    pass 
                try :
                    if hasattr (self ,'main_controller')and self .main_controller is not None and hasattr (self .main_controller ,'load_all_data'):
                        try :
                            self .main_controller .load_all_data ()
                        except Exception :
                            pass 
                except Exception :
                    pass 
            return ok 
        except Exception :
            return False 

    def update_student (self ,user_id ,data :dict ):
        try :
            affected_account =(data .get ("email")or '').strip ()
            current_user_id = getattr(self, 'current_user_id', None)
            ok =self .user_model .update_user (
            user_id ,
            username =data .get ("email"),
            password =data .get ("password")if data .get ("password")else None ,
            status =data .get ("status"),
            performed_by=current_user_id
            )

            if ok :
                try :
                    if not affected_account :
                        rec =self .user_model .get_user_by_id (user_id )or {}
                        affected_account =(rec .get ('username')or '').strip ()
                except Exception :
                    pass 
                try :
                    self ._log_account_transaction (
                    transaction_type ='Updated Student Account',
                    affected_account =affected_account or f'User #{user_id }',
                    validation ='Student account details updated',
                    status ='Success',
                    )
                except Exception :
                    pass 
                try :
                    if hasattr (self ,'main_controller')and self .main_controller is not None and hasattr (self .main_controller ,'load_all_data'):
                        try :
                            self .main_controller .load_all_data ()
                        except Exception :
                            pass 
                except Exception :
                    pass 
            return ok 
        except Exception :
            return False 

    def open_add_popup (self ,parent_view =None ):
        try :
            from view .admin_StudManPopUp_view import AdminStudManPopUpView 
            from controller .admin_StudManPopUp_controller import AdminStudManPopUpController 

            dialog =AdminStudManPopUpView ()
            popup_ctrl =AdminStudManPopUpController (self ,dialog )

            dialog .exec ()
            if getattr (popup_ctrl ,"last_added",None ):
                view_to_refresh =parent_view if parent_view is not None else getattr (self ,"view",None )
                if view_to_refresh and hasattr (view_to_refresh ,"load_students"):
                    accounts =self .get_all_students_for_view ()
                    view_to_refresh .load_students (accounts )
                return popup_ctrl .last_added 
            return None 
        except Exception :
            import traceback 
            traceback .print_exc ()
            return None 

    def open_edit_popup (self ,user ,parent_view =None ):
        try :
            from view .admin_ManagementEdit_view import AdminManagementEditView 
            from controller .admin_ManagementEdit_controller import AdminManagementEditController 

            dialog =AdminManagementEditView (user )
            edit_ctrl =AdminManagementEditController (self ,dialog ,user )

            dialog .exec ()
            if getattr (edit_ctrl ,"last_updated",None ):
                view_to_refresh =parent_view if parent_view is not None else getattr (self ,"view",None )
                if view_to_refresh and hasattr (view_to_refresh ,"load_students"):
                    accounts =self .get_all_students_for_view ()
                    view_to_refresh .load_students (accounts )
                return edit_ctrl .last_updated 
            return None 
        except Exception :
            import traceback 
            traceback .print_exc ()
            return None 
