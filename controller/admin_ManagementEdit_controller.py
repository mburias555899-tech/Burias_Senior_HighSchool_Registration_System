

class AdminManagementEditController :
    def __init__ (self ,parent_sm_controller ,view ,user ):
        self .parent =parent_sm_controller 
        self .view =view 
        self .user =user or {}
        self .last_updated =None 


        try :
            self .view .submit_btn .clicked .connect (self .handle_submit )
        except Exception :
            pass 

    def handle_submit (self ):
        data =self .view .get_form_data ()
        user_id =self .user .get ("user_id")

        try :
            pw =data .get ("password")


            if pw is None or pw ==""or pw =="********":
                data ["password"]=None 

            ok =self .parent .update_student (user_id ,data )
        except Exception :
            ok =False 

        if ok :
            self .last_updated =True 
            try :
                self .view .accept ()
            except Exception :
                try :
                    self .view .close ()
                except Exception :
                    pass 