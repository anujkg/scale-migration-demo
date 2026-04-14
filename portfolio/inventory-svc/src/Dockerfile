FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src
COPY src/Inventory.Api/Inventory.Api.csproj src/Inventory.Api/
RUN dotnet restore src/Inventory.Api/Inventory.Api.csproj
COPY . .
RUN dotnet publish src/Inventory.Api/Inventory.Api.csproj -c Release -o /app/publish

FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS runtime
WORKDIR /app

# Security: non-root user
RUN adduser --disabled-password --gecos "" --uid 1000 appuser
USER appuser

COPY --from=build /app/publish .
EXPOSE 5001
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD ["dotnet", "Inventory.Api.dll", "--urls", "http://+:5001/healthz"]
ENTRYPOINT ["dotnet", "Inventory.Api.dll"]
