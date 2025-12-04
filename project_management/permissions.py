from rest_framework import permissions


class IsProjectMemberOrReadOnly(permissions.BasePermission):

    def has_object_permission(self, request, view, obj):
        user = request.user
        project = obj.project
        return user.is_authenticated and (
            obj.uploaded_by == user
            or user == project.owner
            or user in project.members.all()
        )


class IsTaskRelatedProjectMemberOrManager(permissions.BasePermission):

    def has_object_permission(self, request, view, obj):
        user = request.user
        project = obj.project
        if request.method in permissions.SAFE_METHODS:
            return user.is_authenticated and (
                project.owner == user or user in project.members.all()
            )

        return user.is_authenticated and (
            project.owner == user or getattr(user, "is_manager", False)
        )
