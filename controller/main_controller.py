"""
Main Controller
Coordinates navigation between login and dashboards
"""
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
import logging

from view.login_view import LoginView
from controller.login_controller import LoginController
from controller.admin_controller import AdminController
from controller.registrar_reports_controller import ReportController


class MainController:
	"""Orchestrates application flow and view switching"""

	def __init__(self, app: QApplication):
		logging.debug("MainController.__init__ start")
		self.app = app
		self.login_view = LoginView()
		logging.debug("LoginView created")
		self.current_controller = None

		# ✅ FIX: persist the currently logged-in user id so other pages can reuse it
		self.current_user_id = None
		self.user_data = {}   # optional container that other controllers may read

		# Create login controller and wire it
		try:
			self.login_controller = LoginController(self.login_view, self)
			self.login_view.set_controller(self.login_controller)
		except Exception:
			logging.exception("Failed to create LoginController")
		logging.debug("MainController.__init__ end")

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

	def _embed_into_parent(self, parent, view):
		"""Embed the most appropriate inner widget of `view` into `parent`.

		This prevents embedding a full view (with its own sidebar) into the
		dashboard and avoids duplicate sidebars.
		"""
		if parent is None or view is None:
			return
		# attempt to unwrap common content container attributes
		widget = None
		for attr in ('content_frame', 'content', 'body_container', 'content_widget'):
			try:
				candidate = getattr(view, attr, None)
				if candidate is not None:
					widget = candidate
					break
			except Exception:
				pass
		if widget is None:
			widget = view
		try:
			parent.set_main_content(widget)
		except Exception:
			try:
				parent.set_main_content(view)
			except Exception:
				pass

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

	def show_registrar_dashboard(self, user_id, parent=None):
		"""Show the registrar dashboard.

		If `parent` is provided and supports `set_main_content`, embed the dashboard
		view into the parent instead of opening a new top-level window.
		"""
		user_id = self._resolve_user_id(user_id)
		self._set_current_user(user_id)
		print(f"MainController: show_registrar_dashboard user_id={user_id}")

		# If caller didn't provide a parent, but we are already inside a registrar
		# view that supports embedding, use it so navigation stays in the same window.
		previous = getattr(self, 'current_controller', None)
		try:
			if parent is None and previous is not None and hasattr(previous, 'view') and hasattr(previous.view, 'set_main_content'):
				parent = previous.view
		except Exception:
			pass

		from controller.registrar_dashboard_controller import RegistrarDashboardController

		# Reuse existing controller/view when possible to avoid duplicates
		if isinstance(getattr(self, 'current_controller', None), RegistrarDashboardController):
			existing = self.current_controller
			try:
				# if parent supports embedding, embed existing view
				if parent is not None and hasattr(parent, 'set_main_content') and hasattr(existing, 'view') and existing.view is not None:
					try:
						self._embed_into_parent(parent, existing.view)
						return
					except Exception:
						pass
				# otherwise, just ensure the existing view is shown
				if hasattr(existing, 'view') and existing.view is not None:
					try:
						if hasattr(existing.view, 'showMaximized'):
							existing.view.showMaximized()
						else:
							existing.view.show()
						return
					except Exception:
						pass
			except Exception:
				pass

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
				view = self.current_controller.open_view(parent=parent)
			except Exception:
				view = None
		elif hasattr(self.current_controller, "show"):
			try:
				self.current_controller.show()
			except Exception:
				pass

		try:
			# If embedding is requested and possible, embed the view into parent
			if parent is not None and view is not None:
				try:
					if hasattr(parent, "set_main_content"):
						try:
							self._embed_into_parent(parent, view)
							self.current_controller = self.current_controller
							return
						except Exception:
							pass
				except Exception:
					pass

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

	def show_registration(self, user_id=None, parent=None):
		"""Open the registrar registration list view (used by registrar menu)."""
		user_id = self._resolve_user_id(user_id)
		self._set_current_user(user_id)

		from controller.registrar_registration_controller import (
			RegistrarRegistrationController,
		)

		# Reuse existing registration controller when appropriate
		if isinstance(getattr(self, 'current_controller', None), RegistrarRegistrationController):
			existing = self.current_controller
			try:
				if (getattr(existing, 'user_id', None) == user_id) or user_id is None:
					if parent is not None and hasattr(parent, 'set_main_content') and hasattr(existing, 'view') and existing.view is not None:
						try:
							self._embed_into_parent(parent, existing.view)
							return
						except Exception:
							pass
					try:
						if hasattr(existing, 'view') and existing.view is not None:
							existing.view.show()
							return
					except Exception:
						pass
			except Exception:
				pass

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
				view = self.current_controller.open_view(parent=parent)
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

		# If parent supports embedding, embed and return
		if parent is not None and view is not None:
			try:
				if hasattr(parent, "set_main_content"):
					try:
						self._embed_into_parent(parent, view)
						self.current_controller = self.current_controller
						return
					except Exception:
						pass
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

	def show_validation(self, user_id=None, parent=None):
		"""Open the registrar validation view (pending registrations only)."""
		try:
			user_id = self._resolve_user_id(user_id)
			self._set_current_user(user_id)

			from controller.registrar_validation_controller import (
				RegistrarValidationController,
			)

			previous = getattr(self, "current_controller", None)

			# Reuse existing validation controller if present
			if isinstance(previous, RegistrarValidationController):
				existing = previous
				try:
					if (getattr(existing, 'user_id', None) == user_id) or user_id is None:
						# prefer embedding into previous host or provided parent
						parent_candidate = None
						if hasattr(existing, 'view') and hasattr(existing.view, 'set_main_content'):
							parent_candidate = existing.view
						if parent_candidate is not None and hasattr(parent_candidate, 'set_main_content') and hasattr(existing, 'view') and existing.view is not None:
							try:
								self._embed_into_parent(parent_candidate, existing.view)
								self.current_controller = existing
								return
							except Exception:
								pass
						try:
							if hasattr(existing, 'view') and existing.view is not None:
								existing.view.show()
								self.current_controller = existing
								return
						except Exception:
							pass
				except Exception:
					pass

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
					try:
						self._embed_into_parent(previous.view, view)
						self.current_controller = val_controller
						return
					except Exception:
						pass
			except Exception:
				pass

			# If parent supports embedding, embed into parent
			if parent is not None and view is not None:
				try:
					if hasattr(parent, "set_main_content"):
						try:
							self._embed_into_parent(parent, view)
							self.current_controller = val_controller
							return
						except Exception:
							pass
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

	def show_reports(self, user_id=None, parent=None):
		"""Open the registrar reports view (used by registrar menu)."""
		try:
			user_id = self._resolve_user_id(user_id)
			self._set_current_user(user_id)

			from controller.registrar_reports_controller import ReportController

			# Reuse existing reports controller when possible
			if isinstance(getattr(self, 'current_controller', None), ReportController):
				existing = self.current_controller
				try:
					if (getattr(existing, 'user_id', None) == user_id) or user_id is None:
						if parent is not None and hasattr(parent, 'set_main_content') and hasattr(existing, 'view') and existing.view is not None:
							try:
								self._embed_into_parent(parent, existing.view)
								return
							except Exception:
								pass
						try:
							if hasattr(existing, 'view') and existing.view is not None:
								existing.view.show()
								return
						except Exception:
							pass
				except Exception:
					pass

			try:
				self.current_controller = ReportController(self, user_id)
			except TypeError:
				try:
					self.current_controller = ReportController(self)
				except TypeError:
					self.current_controller = ReportController()

			view = None
			if hasattr(self.current_controller, "open_view"):
				try:
					view = self.current_controller.open_view(parent=parent)
				except Exception:
					view = None
			elif hasattr(self.current_controller, "show"):
				try:
					self.current_controller.show()
				except Exception:
					pass

			try:
				# If embedding requested and parent supports it, embed
				if parent is not None and view is not None:
					try:
						if hasattr(parent, "set_main_content"):
							try:
								self._embed_into_parent(parent, view)
								self.current_controller = self.current_controller
								return
							except Exception:
								pass
					except Exception:
						pass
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