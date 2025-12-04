from django.db.models import Q
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Comment, Document, Project, Task, User
from .permissions import IsProjectMemberOrReadOnly, IsTaskRelatedProjectMemberOrManager
from .serializers import (
    CommentSerializer,
    DocumentSerializer,
    ProjectSerializer,
    TaskSerializer,
    UserRegisterSerializer,
)


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [permissions.AllowAny]


class LoginView(TokenObtainPairView):
    permission_classes = [permissions.AllowAny]


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def LogoutView(request):
    try:
        refresh_token = request.data["refresh"]
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({"detail": "Successfully logged out."})
    except Exception as e:
        return Response({"error": str(e)}, status=400)


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user) | Project.objects.filter(
            members=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user_projects = Project.objects.filter(
            owner=self.request.user
        ) | Project.objects.filter(members=self.request.user)
        return Task.objects.filter(project__in=user_projects)

    @action(
        detail=True,
        methods=["post"],
        url_path="assign",
        permission_classes=[
            permissions.IsAuthenticated,
            IsTaskRelatedProjectMemberOrManager,
        ],
    )
    def assign(self, request, pk=None):

        task = self.get_object()
        user_id = request.data.get("assigned_to")
        if not user_id:
            return Response(
                {"error": "assigned_to is required"}, status=status.HTTP_400_BAD_REQUEST
            )
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return Response(
                {"error": "User not found"}, status=status.HTTP_404_NOT_FOUND
            )

        project = task.project
        if not (user == project.owner or user in project.members.all()):
            return Response(
                {"error": "User is not a member of project"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        task.assigned_to = user
        task.save()
        return Response(self.get_serializer(task).data, status=status.HTTP_200_OK)


class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [permissions.IsAuthenticated, IsProjectMemberOrReadOnly]

    def get_queryset(self):
        projects = Project.objects.filter(
            owner=self.request.user
        ) | Project.objects.filter(members=self.request.user)
        return Document.objects.filter(project__in=projects)

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):

        projects = Project.objects.filter(
            owner=self.request.user
        ) | Project.objects.filter(members=self.request.user)
        tasks = Task.objects.filter(project__in=projects)
        return Comment.objects.filter(Q(project__in=projects) | Q(task__in=tasks)).distinct()

    def perform_create(self, serializer):
        serializer.save(autor=self.request.user)
