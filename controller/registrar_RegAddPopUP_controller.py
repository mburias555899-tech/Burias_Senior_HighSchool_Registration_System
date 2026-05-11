from typing import Optional 
from model .registration_model import RegistrationModel 
from model .student_model import StudentModel 
from model .user_model import UserModel 
from datetime import date 
import secrets 
from PyQt6 .QtWidgets import QMessageBox 


class RegistrarRegAddPopupController :
    def __init__ (self ,parent_controller ,user_id :Optional [int ]=None ):
        self .parent_controller =parent_controller 


        if user_id is None :
            try :
                user_id =getattr (parent_controller ,'user_id',None )
            except Exception :
                user_id =None 

        self .user_id =user_id 
        self .registration_model =RegistrationModel ()
        self .view =None 

        self ._submitting =False 

    def open_view (self ,parent =None ):
        from view .registrar_RegAddPopUP_view import RegistrarRegAddPopupView 

        self .view =RegistrarRegAddPopupView (parent )
        self .view .set_controller (self )
        return self .view 

    def submit (self ,data :dict ):
        try :

            if self ._submitting :
                return False 
            self ._submitting =True 


            user_model =UserModel ()
            email =data .get ('email')
            if not email :
                try :
                    if self .view :
                        QMessageBox .warning (self .view ,'Error','Email is required.')
                    elif self .parent_controller and getattr (self .parent_controller ,'view',None ):
                        QMessageBox .warning (self .parent_controller .view ,'Error','Email is required.')
                except Exception :
                    pass 
                return False 

            found_user =user_model .get_user_by_username (email )
            created_user_id =None 
            if not found_user :

                try :
                    temp_password =secrets .token_urlsafe (8 )

                    new_user_id =user_model .create_user (email ,temp_password ,role ='student',status ='ACTIVE')
                    if not new_user_id :
                        try :
                            if self .view :
                                QMessageBox .warning (self .view ,'Error','Failed to create user account for provided email.')
                            elif self .parent_controller and getattr (self .parent_controller ,'view',None ):
                                QMessageBox .warning (self .parent_controller .view ,'Error','Failed to create user account for provided email.')
                        except Exception :
                            pass 
                        return False 
                    created_user_id =new_user_id 
                except Exception :
                    try :
                        if self .view :
                            QMessageBox .warning (self .view ,'Error','Failed to create user account for provided email.')
                        elif self .parent_controller and getattr (self .parent_controller ,'view',None ):
                            QMessageBox .warning (self .parent_controller .view ,'Error','Failed to create user account for provided email.')
                    except Exception :
                        pass 
                    return False 
            else :
                created_user_id =found_user .get ('user_id')or found_user .get ('id')


            try :
                birth_str =data .get ('birth_date')
                if birth_str :
                    try :
                        dob =date .fromisoformat (birth_str )
                        today =date .today ()
                        age =today .year -dob .year -((today .month ,today .day )<(dob .month ,dob .day ))

                        data ['age']=age 
                    except Exception :
                        pass 
            except Exception :
                pass 


            student_model =StudentModel ()
            student_id =None 
            try :
                existing =None 
                try :
                    existing =student_model .get_student_by_user_id (created_user_id )
                except Exception :
                    existing =None 
                if not existing :
                    try :
                        existing =student_model .get_student_by_email (email )
                    except Exception :
                        existing =None 

                if existing and existing .get ('student_id'):
                    student_id =existing .get ('student_id')
                else :

                    try :
                        by_email =student_model .get_student_by_email (email )
                        if by_email and by_email .get ('student_id'):
                            student_id =by_email .get ('student_id')
                        else :
                            student_id =student_model .create_student (
                            created_user_id ,
                            data .get ('first_name'),
                            data .get ('last_name'),
                            data .get ('email'),
                            phone =data .get ('phone'),
                            address =data .get ('address'),
                            birth_date =data .get ('birth_date'),
                            gender =data .get ('gender'),
                            lrn =data .get ('lrn')
                            )
                            if not student_id :
                                raise Exception("Student creation returned None")
                    except Exception as student_error :
                        print(f"Student creation error: {student_error}")
                        try :
                            # Try one more time with basic parameters
                            student_id =student_model .create_student (
                            created_user_id ,
                            data .get ('first_name'),
                            data .get ('last_name'),
                            data .get ('email'),
                            phone =data .get ('phone'),
                            address =data .get ('address'),
                            birth_date =data .get ('birth_date'),
                            gender =data .get ('gender'),
                            lrn =data .get ('lrn')
                            )
                        except Exception as retry_error :
                            print(f"Student creation retry error: {retry_error}")
                            student_id =None
            except Exception as general_error :
                print(f"General student error: {general_error}")
                student_id =None 

            if not student_id :
                if self .parent_controller and getattr (self .parent_controller ,'view',None ):
                    self .parent_controller .view .show_error ('Failed to create or locate student record.')
                return False 


            try :
                profile_updates ={}

                for key in (
                'lrn','age','birth_date','gender','phone','address',
                'first_name','middle_name','last_name',
                'guardian_name','guardian_phone'
                ):
                    v =data .get (key )
                    if v is not None :
                        sv =str (v ).strip ()
                        if sv :
                            profile_updates [key ]=v 
                if profile_updates :
                    try :
                        student_model .update_student (student_id ,profile_updates )
                    except Exception :
                        pass 
            except Exception :
                pass 


            registration_date =date .today ()
            registration_id =None 
            try :
                if hasattr (self .registration_model ,'create_registration'):
                    registration_id =self .registration_model .create_registration (student_id ,registration_date )
                    if not registration_id :
                        raise Exception("Registration creation returned None")
            except Exception as reg_error :
                print(f"Registration creation error: {reg_error}")
                registration_id =None 

            if not registration_id :
                if self .parent_controller and getattr (self .parent_controller ,'view',None ):
                    try :
                        self .parent_controller .view .show_error ('Failed to create registration record.')
                    except Exception :
                        pass 
                return False 


            try :
                if hasattr (self .registration_model ,'set_registration_creator'):
                    self .registration_model .set_registration_creator (registration_id ,self .user_id )
            except Exception :
                pass 




            try :
                if hasattr (self .registration_model ,'update_registration_program'):
                    self .registration_model .update_registration_program (
                    registration_id ,
                    strand =data .get ('strand'),
                    track =data .get ('track'),
                    year_level =data .get ('year_level')
                    )
            except Exception :
                pass 


            try :
                extra ={}
                if data .get ('strand')and not str (data .get ('strand')).startswith ('Select'):
                    extra ['strand']=data .get ('strand')
                if data .get ('track')and not str (data .get ('track')).startswith ('Select'):
                    extra ['track']=data .get ('track')
                if data .get ('year_level')and not str (data .get ('year_level')).startswith ('Select'):
                    extra ['year_level']=data .get ('year_level')
                if extra :
                    try :
                        student_model .update_student (student_id ,extra )
                    except Exception :
                        pass 
            except Exception :
                pass 

            if self .parent_controller and getattr (self .parent_controller ,'view',None ):
                try :
                    self .parent_controller .view .show_success ('Registration added')
                except Exception :
                    pass 


            # Simple validation flow - avoid complex nested calls that cause crashes
            try :
                # Just show success message and close the popup
                if self .view :
                    try :
                        self .view .close ()
                    except Exception :
                        pass 
            except Exception :
                pass 

            return True 

        except Exception as e :
            if self .parent_controller and getattr (self .parent_controller ,'view',None ):
                self .parent_controller .view .show_error (f'Error adding registration: {e }')
            return False 

        finally :

            try :
                self ._submitting =False 
            except Exception :
                pass 

    def close (self ):
        if self .view :
            try :
                self .view .close ()
            except Exception :
                pass 