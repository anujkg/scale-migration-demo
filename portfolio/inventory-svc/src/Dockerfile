FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /app
COPY . .
RUN dotnet publish src/Inventory.Api/Inventory.Api.csproj -c Release -o /out

# ISSUE: Using SDK image for runtime — oversized, same as DOA
FROM mcr.microsoft.com/dotnet/sdk:8.0
WORKDIR /app
COPY --from=build /out .
# ISSUE: No non-root user
# ISSUE: No HEALTHCHECK
EXPOSE 5001
ENTRYPOINT ["dotnet", "Inventory.Api.dll"]
