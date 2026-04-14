FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src
COPY src/HrPortal.Web/HrPortal.Web.csproj src/HrPortal.Web/
RUN dotnet restore src/HrPortal.Web/HrPortal.Web.csproj
COPY . .
RUN dotnet publish src/HrPortal.Web/HrPortal.Web.csproj -c Release -o /app/publish

FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS runtime
WORKDIR /app

# Security: non-root user
RUN adduser --disabled-password --gecos "" --uid 1000 appuser
USER appuser

COPY --from=build /app/publish .
EXPOSE 5002
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD ["dotnet", "HrPortal.Web.dll", "--urls", "http://+:5002/healthz"]
ENTRYPOINT ["dotnet", "HrPortal.Web.dll"]
