from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from matdom_app.models import Contact
from matdom_app.serializers import ContactSerializer

@api_view(['POST'])
def contact_api(request):
    if request.method == 'POST':
        serializer = ContactSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Success"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)





