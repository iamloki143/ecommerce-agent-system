
def collect_results(agent_results):
    """
    Collects specialist agent results and separates
    successful executions from failures.
    """

    successful_results = []
    failed_results = []

    for result in agent_results:

        if result["status"] == "completed":
            successful_results.append(result)

        else:
            failed_results.append(result)

    return {
        "total_agents": len(agent_results),
        "successful_count": len(successful_results),
        "failed_count": len(failed_results),
        "successful_results": successful_results,
        "failed_results": failed_results,
    }
