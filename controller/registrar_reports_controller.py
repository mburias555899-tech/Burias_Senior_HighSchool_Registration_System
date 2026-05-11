from report.report_generator import generate_registrar_pdf

class ReportController:

    def __init__(self, db_connection):
        self.db = db_connection


    # SUMMARY COUNTS
    def get_summary(self, school_year=None):

        cursor = self.db.cursor(dictionary=True)

        query = """
        SELECT 
            COUNT(*) AS total,
            SUM(CASE WHEN status='Approved' THEN 1 ELSE 0 END) AS approved,
            SUM(CASE WHEN status='Disapproved' THEN 1 ELSE 0 END) AS disapproved,
            SUM(CASE WHEN status='Pending' THEN 1 ELSE 0 END) AS pending,
            SUM(CASE WHEN year_level='Grade 11' THEN 1 ELSE 0 END) AS grade11,
            SUM(CASE WHEN year_level='Grade 12' THEN 1 ELSE 0 END) AS grade12
        FROM registrations
        """
        
        params = []
        if school_year:
            query += " WHERE school_year = %s"
            params.append(school_year)

        cursor.execute(query, params)
        result = cursor.fetchone()

        cursor.close()

        return result


    # TRANSACTION LOG
    def get_transaction_log(self, school_year=None):

        cursor = self.db.cursor(dictionary=True)

        query = """
        SELECT
            t.transaction_date,
            t.transaction_type,
            t.description,
            t.performed_by,
            u.username AS performed_by_name,
            IFNULL(u.display_name, u.username) AS performer_display_name,
            r.registration_id,
            r.status AS registration_status,
            s.first_name,
            s.last_name,
            CONCAT(s.first_name, ' ', s.last_name) AS student_name,
            r.year_level,
            r.track,
            r.strand,
            r.school_year
        FROM transactions t
        LEFT JOIN users u ON t.performed_by = u.user_id
        LEFT JOIN registrations r ON t.registration_id = r.registration_id
        LEFT JOIN students s ON r.student_id = s.student_id
        WHERE t.transaction_type NOT IN ('User Update', 'User Creation', 'User Deletion', 'Archived Student Account', 'Deleted Student Account', 'Updated Staff Account', 'Deleted Staff Account', 'User Deletion', 'User Update', 'User Creation')
        """
        
        # Remove school year filtering to ensure all transactions appear
        params = []
            
        query += " ORDER BY t.transaction_date DESC"

        cursor.execute(query, params)
        rows = cursor.fetchall()

        cursor.close()

        return rows


    # SCHOOL YEARS
    def get_school_years(self):
        cursor = self.db.cursor(dictionary=True)

        query = """
        SELECT DISTINCT school_year
        FROM registrations 
        WHERE school_year IS NOT NULL AND school_year != ''
        ORDER BY school_year DESC
        """

        cursor.execute(query)
        rows = cursor.fetchall()
        school_years = [row['school_year'] for row in rows]

        cursor.close()
        return school_years

    # STRAND DISTRIBUTION
    def get_strand_distribution(self, school_year=None):

        cursor = self.db.cursor()

        query = """
        SELECT strand, COUNT(*)
        FROM registrations
        """
        
        params = []
        if school_year:
            query += " WHERE school_year = %s"
            params.append(school_year)
            
        query += " GROUP BY strand"

        cursor.execute(query, params)
        data = cursor.fetchall()

        cursor.close()

        return data


    # EXPORT PDF
    def export_pdf(self, filename="registrar_report.pdf", school_year=None, prepared_by=None):

        summary = self.get_summary(school_year)
        transactions = self.get_transaction_log(school_year)
        strands = self.get_strand_distribution(school_year)

        generate_registrar_pdf(
            filename,
            summary,
            transactions,
            strands,
            prepared_by=prepared_by or "Registrar",
            school_year=school_year or "2025-2026"
        )


class RegistrarReportController:

    def __init__(self, main_controller=None, user_id=None):
        self.main_controller = main_controller
        self.user_id = user_id
        self._temp_db = None
        self.view = None

    def _get_connection(self):
        # Try to obtain a DB connection from main_controller.db if available
        try:
            if hasattr(self.main_controller, 'db') and self.main_controller.db is not None:
                return self.main_controller.db.get_connection()
        except Exception:
            pass
        
        # Fallback: create a temporary DatabaseConnection
        try:
            from database.database import DatabaseConnection
            db = DatabaseConnection()
            db.connect()
            self._temp_db = db
            return db.get_connection()
        except Exception:
            return None

    def _get_current_user_name(self):
        """Get the current logged-in user's name"""
        if not self.user_id:
            return "Registrar"
        
        try:
            conn = self._get_connection()
            if not conn:
                return "Registrar"
            
            cursor = conn.cursor(dictionary=True)
            query = """
            SELECT username, display_name 
            FROM users 
            WHERE user_id = %s
            """
            cursor.execute(query, (self.user_id,))
            user = cursor.fetchone()
            cursor.close()
            
            if user:
                # Use display_name if available, otherwise username
                display_name = user.get('display_name', '').strip()
                username = user.get('username', '').strip()
                return display_name if display_name else username
            else:
                return "Registrar"
                
        except Exception:
            return "Registrar"

    def open_view(self, parent=None):
        try:
            from view.registrar_reports_view import RegistrarReportsView
        except Exception:
            return None

        try:
            conn = self._get_connection()
            rc = ReportController(conn) if conn is not None else ReportController(conn)

            # create and populate view
            view = RegistrarReportsView(parent)
            try:
                view.set_controller(self)
            except Exception:
                pass

            # Get current school year and populate dropdown
            try:
                school_years = rc.get_school_years() or []
                view.set_school_years(school_years)
            except Exception:
                pass
            
            # Get selected school year (default to current year)
            selected_school_year = view.get_selected_school_year()
            
            # summary
            try:
                summary = rc.get_summary(selected_school_year) or {}
                total = summary.get('total', 0)
                approved = summary.get('approved', 0)
                disapproved = summary.get('disapproved', 0)
                pending = summary.get('pending', 0)
                try:
                    view.update_counts(total, approved, disapproved, pending)
                except Exception:
                    pass
            except Exception:
                pass

            # transactions
            try:
                tx_rows = rc.get_transaction_log(selected_school_year) or []
                formatted = []
                for r in tx_rows:
                    # Additional filtering to exclude admin transactions
                    transaction_type = r.get('transaction_type', '')
                    
                    # Skip admin-only transactions
                    if transaction_type in ['User Update', 'User Creation', 'User Deletion', 'Archived Student Account']:
                        continue
                    # Format the performed by name
                    performed_by = r.get('performer_display_name') or r.get('performed_by_name') or 'Unknown'
                    
                    # Format transaction date to match reference: YYYY-MM-DD HH:MM
                    tx_date = r.get('transaction_date')
                    if tx_date:
                        try:
                            from datetime import datetime
                            if isinstance(tx_date, datetime):
                                tx_date = tx_date.strftime('%Y-%m-%d %H:%M')
                            else:
                                # Parse string datetime and format
                                tx_str = str(tx_date)
                                if len(tx_str) >= 16:
                                    tx_date = tx_str[:16]  # Take YYYY-MM-DD HH:MM part
                                else:
                                    tx_date = tx_str[:16]
                        except Exception:
                            tx_date = str(tx_date)[:16] if tx_date else ''
                    else:
                        tx_date = ''
                    
                    # Format description based on transaction type
                    description = r.get('description', '')
                    transaction_type = r.get('transaction_type', '')
                    
                    if transaction_type == 'Registration Receipt' and description and description.startswith('{'):
                        # Extract receipt number from JSON
                        try:
                            import json
                            desc_data = json.loads(description)
                            receipt_number = desc_data.get('receipt_number', '')
                            if receipt_number:
                                description = f"Receipt generated ({receipt_number})"
                            else:
                                description = "Receipt generated"
                        except Exception:
                            description = "Receipt generated"
                    elif transaction_type == 'Registration Approved':
                        # Use the detailed description from database if it contains student info
                        if description and any(keyword in description for keyword in ['Approved registration for', 'LRN:', 'Grade:', 'Strand:']):
                            # Keep the detailed description, but truncate if too long
                            if len(description) > 80:
                                description = description[:77] + "..."
                        else:
                            # Fallback for old transactions
                            description = "Approved by registrar (Validation)"
                    elif transaction_type == 'Registration Rejected':
                        # Use the detailed description from database if it contains student info
                        if description and any(keyword in description for keyword in ['Rejected registration for', 'LRN:', 'Reason:']):
                            # Keep the detailed description, but truncate if too long
                            if len(description) > 80:
                                description = description[:77] + "..."
                        else:
                            # Fallback for old transactions
                            description = "Rejected by registrar (Validation)"
                    elif transaction_type == 'Registration Receipt':
                        # Use the detailed description from database if it contains student info
                        if description and any(keyword in description for keyword in ['Generated receipt for', 'LRN:', 'Receipt #:']):
                            # Keep the detailed description, but truncate if too long
                            if len(description) > 80:
                                description = description[:77] + "..."
                        else:
                            # Fallback for old transactions
                            description = "Receipt generated"
                    elif description and not description.startswith('{'):
                        # For plain text descriptions, truncate if too long
                        if len(description) > 80:
                            description = description[:77] + "..."
                        elif not description:
                            # Use transaction type if description is empty
                            description = transaction_type
                    else:
                        description = transaction_type if transaction_type else ''
                    
                    # Get student name - use the formatted student_name from query
                    student_name = r.get('student_name', '')
                    if not student_name:
                        # Fallback to first_name + last_name
                        first_name = r.get('first_name', '')
                        last_name = r.get('last_name', '')
                        if first_name or last_name:
                            student_name = f"{first_name} {last_name}".strip()
                    
                    # Get registration status
                    status = r.get('registration_status', '')
                    if not status and transaction_type == 'Registration Approved':
                        status = 'Approved'
                    
                    # Handle track field with fallback
                    track = r.get('track') or ''
                    if not track:
                        # Try to get track from strand mapping or set default
                        strand = r.get('strand', '')
                        if strand in ['STEM', 'ABM', 'HUMSS', 'GAS']:
                            track = 'ACADEMIC'  # These strands are typically academic
                        elif strand in ['ICT', 'HE', 'IA', 'AFA']:
                            track = 'TVL'  # These strands are typically TVL
                        else:
                            track = 'ACADEMIC'  # Default fallback
                    
                    formatted.append({
                        'transaction_date': tx_date,
                        'transaction_type': transaction_type,
                        'description': description,
                        'performed_by_name': performed_by,
                        'student_name': student_name,
                        'year_level': r.get('year_level') or '',
                        'track': track,
                        'strand': r.get('strand') or '',
                        'status': status
                    })
                try:
                    view.populate_transaction_log(formatted)
                except Exception:
                    pass
            except Exception:
                pass

            # wire refresh and print buttons
            try:
                if hasattr(view, 'refresh_btn'):
                    try:
                        view.refresh_btn.clicked.connect(lambda: self.refresh_report(view, rc))
                    except Exception:
                        pass
                if hasattr(view, 'school_year_cb'):
                    try:
                        view.school_year_cb.currentTextChanged.connect(lambda: self.refresh_report(view, rc))
                    except Exception:
                        pass
                if hasattr(view, 'print_btn'):
                    try:
                        def print_pdf():
                            try:
                                current_school_year = view.get_selected_school_year()
                                print(f"Generating PDF for school year: {current_school_year}")
                                
                                # Generate filename with timestamp
                                from datetime import datetime
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                filename = f"registrar_report_{timestamp}.pdf"
                                
                                # Get current directory
                                import os
                                base_dir = os.getcwd()
                                filepath = os.path.join(base_dir, filename)
                                
                                # Generate PDF with actual user name
                                current_user_name = self._get_current_user_name()
                                rc.export_pdf(
                                    filename=filepath,
                                    school_year=current_school_year,
                                    prepared_by=current_user_name
                                )
                                
                                # Verify PDF was created
                                if os.path.exists(filepath):
                                    file_size = os.path.getsize(filepath)
                                    print(f"✅ PDF created successfully: {file_size} bytes")
                                    
                                    # Show success message
                                    from PyQt6.QtWidgets import QMessageBox
                                    QMessageBox.information(
                                        view, 
                                        "PDF Generated", 
                                        f"Report saved successfully!\n\nFile: {filename}\nSize: {file_size} bytes\nLocation: {base_dir}"
                                    )
                                else:
                                    raise Exception("PDF file was not created")
                                
                            except Exception as e:
                                print(f"PDF generation error: {e}")
                                # Show error message
                                try:
                                    from PyQt6.QtWidgets import QMessageBox
                                    QMessageBox.critical(
                                        view,
                                        "PDF Generation Failed",
                                        f"Failed to generate PDF report:\n\n{str(e)}"
                                    )
                                except Exception:
                                    # If even showing error message fails, just print to console
                                    print(f"PDF Generation Failed: {e}")
                        
                        # Connect the button with error handling
                        try:
                            view.print_btn.clicked.connect(print_pdf)
                            print("✅ Print button connected successfully")
                        except Exception as conn_error:
                            print(f"❌ Button connection failed: {conn_error}")
                            # Try alternative connection method
                            try:
                                view.print_btn.released.connect(print_pdf)
                                print("✅ Print button connected via released signal")
                            except Exception as alt_error:
                                print(f"❌ Alternative connection failed: {alt_error}")
                                # Set up manual click handler as last resort
                                view.print_btn.setProperty("click_handler", print_pdf)
                                
                    except Exception as e:
                        print(f"❌ Failed to set up print button: {e}")
                        import traceback
                        traceback.print_exc()
            except Exception:
                pass

            self.view = view
            return view
        except Exception:
            return None

    def show(self):
        v = None
        try:
            v = self.open_view(parent=None)
        except Exception:
            pass
        try:
            if v is not None:
                v.show()
        except Exception:
            pass

    def refresh_report(self, view, rc):
        """Refresh the report with current school year selection"""
        try:
            # Get selected school year
            selected_school_year = view.get_selected_school_year()
            
            # Refresh summary
            try:
                summary = rc.get_summary(selected_school_year) or {}
                total = summary.get('total', 0)
                approved = summary.get('approved', 0)
                disapproved = summary.get('disapproved', 0)
                pending = summary.get('pending', 0)
                view.update_counts(total, approved, disapproved, pending)
            except Exception:
                pass

            # Refresh transactions
            try:
                tx_rows = rc.get_transaction_log(selected_school_year) or []
                formatted = []
                for r in tx_rows:
                    # Additional filtering to exclude admin transactions
                    transaction_type = r.get('transaction_type', '')
                    
                    # Skip admin-only transactions
                    if transaction_type in ['User Update', 'User Creation', 'User Deletion', 'Archived Student Account']:
                        continue
                    
                    # Format the performed by name
                    performed_by = r.get('performer_display_name') or r.get('performed_by_name') or 'Unknown'
                    
                    # Format transaction date to match reference: YYYY-MM-DD HH:MM
                    tx_date = r.get('transaction_date')
                    if tx_date:
                        try:
                            from datetime import datetime
                            if isinstance(tx_date, datetime):
                                tx_date = tx_date.strftime('%Y-%m-%d %H:%M')
                            else:
                                # Parse string datetime and format
                                tx_str = str(tx_date)
                                if len(tx_str) >= 16:
                                    tx_date = tx_str[:16]  # Take YYYY-MM-DD HH:MM part
                                else:
                                    tx_date = tx_str[:16]
                        except Exception:
                            tx_date = str(tx_date)[:16] if tx_date else ''
                    else:
                        tx_date = ''
                    
                    # Format description based on transaction type
                    description = r.get('description', '')
                    transaction_type = r.get('transaction_type', '')
                    
                    if transaction_type == 'Registration Receipt' and description and description.startswith('{'):
                        # Extract receipt number from JSON
                        try:
                            import json
                            desc_data = json.loads(description)
                            receipt_number = desc_data.get('receipt_number', '')
                            if receipt_number:
                                description = f"Receipt generated ({receipt_number})"
                            else:
                                description = "Receipt generated"
                        except Exception:
                            description = "Receipt generated"
                    elif transaction_type == 'Registration Approved':
                        # Use the detailed description from database if it contains student info
                        if description and any(keyword in description for keyword in ['Approved registration for', 'LRN:', 'Grade:', 'Strand:']):
                            # Keep the detailed description, but truncate if too long
                            if len(description) > 80:
                                description = description[:77] + "..."
                        else:
                            # Fallback for old transactions
                            description = "Approved by registrar (Validation)"
                    elif transaction_type == 'Registration Rejected':
                        # Use the detailed description from database if it contains student info
                        if description and any(keyword in description for keyword in ['Rejected registration for', 'LRN:', 'Reason:']):
                            # Keep the detailed description, but truncate if too long
                            if len(description) > 80:
                                description = description[:77] + "..."
                        else:
                            # Fallback for old transactions
                            description = "Rejected by registrar (Validation)"
                    elif transaction_type == 'Registration Receipt':
                        # Use the detailed description from database if it contains student info
                        if description and any(keyword in description for keyword in ['Generated receipt for', 'LRN:', 'Receipt #:']):
                            # Keep the detailed description, but truncate if too long
                            if len(description) > 80:
                                description = description[:77] + "..."
                        else:
                            # Fallback for old transactions
                            description = "Receipt generated"
                    elif description and not description.startswith('{'):
                        # For plain text descriptions, truncate if too long
                        if len(description) > 80:
                            description = description[:77] + "..."
                        elif not description:
                            # Use transaction type if description is empty
                            description = transaction_type
                    else:
                        description = transaction_type if transaction_type else ''
                    
                    # Get student name
                    student_name = r.get('student_name', '')
                    if not student_name:
                        first_name = r.get('first_name', '')
                        last_name = r.get('last_name', '')
                        if first_name or last_name:
                            student_name = f"{first_name} {last_name}".strip()
                    
                    # Get registration status
                    status = r.get('registration_status', '')
                    if not status and transaction_type == 'Registration Approved':
                        status = 'Approved'
                    
                    # Handle track field with fallback
                    track = r.get('track') or ''
                    if not track:
                        strand = r.get('strand', '')
                        if strand in ['STEM', 'ABM', 'HUMSS', 'GAS']:
                            track = 'ACADEMIC'
                        elif strand in ['ICT', 'HE', 'IA', 'AFA']:
                            track = 'TVL'
                        else:
                            track = 'ACADEMIC'
                    
                    formatted.append({
                        'transaction_date': tx_date,
                        'transaction_type': transaction_type,
                        'description': description,
                        'performed_by_name': performed_by,
                        'student_name': student_name,
                        'year_level': r.get('year_level') or '',
                        'track': track,
                        'strand': r.get('strand') or '',
                        'status': status
                    })
                view.populate_transaction_log(formatted)
            except Exception:
                pass
                
        except Exception:
            pass

    def close_view(self):
        try:
            if self.view is not None:
                try:
                    self.view.close()
                except Exception:
                    pass
                self.view = None
        except Exception:
            pass