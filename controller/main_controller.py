"""
Main Controller
Coordinates navigation between login and dashboards
"""
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from view.login_view import LoginView
from controller.login_controller import LoginController
from controller.admin_controller import AdminController


class MainController:
	"""Orchestrates application flow and view switching"""

	def __init__(self, app: QApplication):
		self.app = app
		self.login_view = LoginView()
		self.current_controller = None

		# ✅ FIX: persist the currently logged-in user id so other pages can reuse it
		self.current_user_id = None
		self.user_data = {}   # optional container that other controllers may read

		# Create login controller and wire it
		self.login_controller = LoginController(self.login_view, self)
		self.login_view.set_controller(self.login_controller)

	# ✅ FIX: helper to remember who is logged in
	def _set_current_user(self, user_id):
		try:
			self.current_user_id = user_id
			# provide common containers for other controllers to read
			self.user_data = {"user_id": user_id}
		except Exception:
			pass

	# ✅ FIX: helper to use stored user id when navigation passes None
	def _resolve_user_id(self, user_id):
		return user_id if user_id is not None else self.current_user_id

	def show_login(self):
		# Close any open dashboard
		if self.current_controller:
			try:
				self.current_controller.close_view()
			except Exception:
				pass
			self.current_controller = None

		# (optional) keep current_user_id; up to you.
		# If you want to clear on logout only, do it in logout().
		self.login_view.clear_fields()
		self.login_view.show()

	def show_admin_dashboard(self, user_id):
		user_id = self._resolve_user_id(user_id)
		self._set_current_user(user_id)
		print(f"MainController: show_admin_dashboard user_id={user_id}")

		try:
			self.current_controller = AdminController(self, user_id)
			try:
				view = getattr(self.current_controller, 'view', None)
				if view is not None:
					if hasattr(view, 'showMaximized'):
						view.showMaximized()
					else:
						view.show()
				else:
					self.current_controller.show()
			except Exception:
				try:
					self.current_controller.show()
				except Exception:
					pass

			try:
				self.login_view.close()
			except Exception:
				pass
		except Exception:
			import traceback
			traceback.print_exc()
			try:
				self.show_login()
			except Exception:
				pass

	def show_registrar_dashboard(self, user_id):
		user_id = self._resolve_user_id(user_id)
		self._set_current_user(user_id)
		print(f"MainController: show_registrar_dashboard user_id={user_id}")

		from controller.registrar_dashboard_controller import RegistrarDashboardController

		try:
			self.current_controller = RegistrarDashboardController(self, user_id)
		except TypeError:
			try:
				self.current_controller = RegistrarDashboardController(self)
			except TypeError:
				self.current_controller = RegistrarDashboardController()

		view = None
		if hasattr(self.current_controller, "open_view"):
			try:
				view = self.current_controller.open_view(parent=None)
			except Exception:
				view = None
		elif hasattr(self.current_controller, "show"):
			try:
				self.current_controller.show()
			except Exception:
				pass

		try:
			self.login_view.close()
		except Exception:
			pass

		try:
			if view is not None:
				try:
					if hasattr(view, "showMaximized"):
						view.showMaximized()
					else:
						view.show()
				except Exception:
					try:
						win = view.window() if hasattr(view, "window") else None
						if win is not None:
							win.showMaximized()
						else:
							try:
								view.setWindowState(
									view.windowState() | Qt.WindowState.WindowMaximized
								)
								view.show()
							except Exception:
								pass
					except Exception:
						pass
		except Exception:
			try:
				self.show_login()
			except Exception:
				pass

	def show_student_dashboard(self, user_id):
		user_id = self._resolve_user_id(user_id)
		self._set_current_user(user_id)
		print(f"MainController: show_student_dashboard user_id={user_id}")

		try:
			from controller.student_dashboard_controller import StudentDashboardController

			try:
				self.current_controller = StudentDashboardController(self, user_id)
			except TypeError:
				try:
					self.current_controller = StudentDashboardController(self)
				except TypeError:
					self.current_controller = StudentDashboardController()

			if hasattr(self.current_controller, "open_view"):
				try:
					view = self.current_controller.open_view(parent=None)

					try:
						self.login_view.close()
					except Exception:
						pass

					try:
						if view is not None:
							view.show()
					except Exception:
						pass
				except Exception:
					view = None
			else:
				try:
					self.current_controller.show()
				except Exception:
					pass

		except Exception:
			try:
				from controller.student_controller import StudentController

				self.current_controller = StudentController(self, user_id)
				self.current_controller.show()

				try:
					self.login_view.close()
				except Exception:
					pass
			except Exception:
				import traceback
				traceback.print_exc()
				try:
					self.show_login()
				except Exception:
					pass

	def logout(self):
		# ✅ FIX: clear the saved login user id on logout
		try:
			self.current_user_id = None
			self.user_data = {}
		except Exception:
			pass

		if self.current_controller:
			try:
				self.current_controller.close_view()
			except Exception:
				pass
			self.current_controller = None
		self.show_login()

	def show_registration(self, user_id=None):
		"""Open the registrar registration list view (used by registrar menu)."""
		user_id = self._resolve_user_id(user_id)
		self._set_current_user(user_id)

		from controller.registrar_registration_controller import (
			RegistrarRegistrationController,
		)

		try:
			self.current_controller = RegistrarRegistrationController(self, user_id)
		except TypeError:
			try:
				self.current_controller = RegistrarRegistrationController(self)
			except TypeError:
				self.current_controller = RegistrarRegistrationController()

		view = None
		if hasattr(self.current_controller, "open_view"):
			try:
				view = self.current_controller.open_view(parent=None)
			except Exception:
				view = None
		elif hasattr(self.current_controller, "show"):
			try:
				self.current_controller.show()
			except Exception:
				pass

		try:
			self.login_view.close()
		except Exception:
			pass

		if view is not None:
			try:
				if hasattr(view, "showMaximized"):
					view.showMaximized()
				else:
					view.show()
			except Exception:
				try:
					win = view.window() if hasattr(view, "window") else None
					if win is not None:
						try:
							win.showMaximized()
						except Exception:
							pass
					else:
						try:
							view.setWindowState(view.windowState() | Qt.WindowState.WindowMaximized)
							view.show()
						except Exception:
							pass
				except Exception:
					pass

	def show_validation(self, user_id=None):
		"""Open the registrar validation view (pending registrations only)."""
		try:
			user_id = self._resolve_user_id(user_id)
			self._set_current_user(user_id)

			from controller.registrar_validation_controller import (
				RegistrarValidationController,
			)

			previous = getattr(self, "current_controller", None)

			val_controller = RegistrarValidationController(self, user_id)

			parent = None
			if previous is not None and hasattr(previous, "view") and hasattr(previous.view, 'set_main_content'):
				parent = previous.view

			view = val_controller.open_view(parent=parent)

			try:
				if (
					previous is not None
					and hasattr(previous, "view")
					and hasattr(previous.view, "set_main_content")
				):
					previous.view.set_main_content(view)
					self.current_controller = val_controller
					return
			except Exception:
				pass

			self.current_controller = val_controller
			try:
				if view is not None:
					view.show()
			except Exception:
				try:
					self.show_login()
				except Exception:
					pass
		except Exception:
			import traceback
			traceback.print_exc()
			try:
				self.show_login()
			except Exception:
				pass

	def show_reports(self, user_id=None):
		"""Open the registrar reports view (used by registrar menu)."""
		try:
			user_id = self._resolve_user_id(user_id)
			self._set_current_user(user_id)

			from controller.registrar_reports_controller import RegistrarReportController

			try:
				self.current_controller = RegistrarReportController(self, user_id)
			except TypeError:
				try:
					self.current_controller = RegistrarReportController(self)
				except TypeError:
					self.current_controller = RegistrarReportController()

			view = None
			if hasattr(self.current_controller, "open_view"):
				try:
					view = self.current_controller.open_view(parent=None)
				except Exception:
					view = None
			elif hasattr(self.current_controller, "show"):
				try:
					self.current_controller.show()
				except Exception:
					pass

			try:
				self.login_view.close()
			except Exception:
				pass

			try:
				if view is not None:
					view.show()
			except Exception:
				try:
					self.show_login()
				except Exception:
					pass
		except Exception:
			import traceback
			traceback.print_exc()
			try:
				self.show_login()
			except Exception:
				pass

	def run(self):
		self.show_login()
		return self.app.exec()