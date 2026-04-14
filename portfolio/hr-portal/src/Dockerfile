FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /app
COPY . .
RUN dotnet publish src/HrPortal.Web/HrPortal.Web.csproj -c Release -o /out

# ISSUE: Using SDK image for runtime — oversized
FROM mcr.microsoft.com/dotnet/sdk:8.0
WORKDIR /app
COPY --from=build /out .
# ISSUE: No non-root user
# ISSUE: No HEALTHCHECK
EXPOSE 5002
ENTRYPOINT ["dotnet", "HrPortal.Web.dll"]
